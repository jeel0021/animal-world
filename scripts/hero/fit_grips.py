"""Refit selected articulated hands, preserving the shared compact pose table.
blender -b --factory-startup --python-exit-code 1 -P scripts/hero/fit_grips.py -- fit Peahen Rhino
"""
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path.cwd()/'scripts/models'))
import check_hand_bits as hold


def pack(table):
    # The original skin used Middle for four fingers. The articulated hand
    # keeps the other three chains as an extra group in the same table.
    turns,items = hold.pack(table).split('const HOLDS := ')
    header,groups = turns.split('const TURNS := ')
    groups,items = json.loads(groups),json.loads(items)
    for person,record in table.items():
        for item,(pose,offset,angle) in record['items'].items():
            digits = {k:q for k,q in record['poses'][pose].items() if k.startswith(('Index','Ring','Pinky'))}
            if not digits: continue
            group = next((key for key,entry in groups.items() if entry==digits),'digits'+str(len(groups)))
            groups[group] = digits
            items[person][item][0].append(group)
    def block(rows):
        return '{\n'+',\n'.join('\t'+json.dumps(k)+': {\n'+',\n'.join(
            '\t\t'+json.dumps(name)+': '+json.dumps(row) for name,row in vals.items()
        )+'\n\t}' for k,vals in rows.items())+'\n}'
    return header+'const TURNS := '+block(groups)+'\n\nconst HOLDS := '+block(items)+'\n'


if __name__ == '__main__':
    table = hold.unpack()
    hold.FINGERS = ('Thumb','Index','Middle','Ring','Pinky')
    assert sys.argv[sys.argv.index('--')+1]=='fit'
    for name in sys.argv[sys.argv.index('--')+2:]:
        size = hold.PEOPLE[name]
        table[name] = hold.inspect(name,size)
        hold.validate(name,size,table[name])
    hold.TABLE.write_text(pack(table))
