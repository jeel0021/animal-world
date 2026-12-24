// Draw lettering with Core Text so conjuncts and vowel marks use the font's shaping tables.
// swift -module-cache-path tmp/cache scripts/models/highway_paint.swift
import AppKit
let bitmap = NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:1024,pixelsHigh:1024,bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,bytesPerRow:0,bitsPerPixel:0)!
let context = NSGraphicsContext(bitmapImageRep:bitmap)!
NSGraphicsContext.current = context
let c = context.cgContext
c.translateBy(x:0,y:1024)
c.scaleBy(x:1,y:-1)
typealias C = NSColor
func rgb(_ hex:Int)->C { C(srgbRed:Double(hex>>16)/255, green:Double(hex>>8 & 255)/255,blue:Double(hex&255)/255,alpha:1) }
let green=rgb(0x006343), white=C.white, red=rgb(0xd31d26), black=rgb(0x101b20), blue=rgb(0x17569b), amber=rgb(0xffae1f)
func rect(_ x:Double,_ y:Double,_ w:Double,_ h:Double,_ color:C,_ r:Double=0) {
    color.setFill()
    NSBezierPath(roundedRect:NSRect(x:x,y:y,width:w,height:h),xRadius:r,yRadius:r).fill()
}
func dot(_ x:Double,_ y:Double,_ r:Double,_ color:C) {
    color.setFill()
    NSBezierPath(ovalIn:NSRect(x:x-r,y:y-r,width:2*r,height:2*r)).fill()
}
func line(_ p:[Double],_ color:C,_ width:Double=0) {
    let path=NSBezierPath()
    path.move(to:NSPoint(x:p[0],y:p[1]))
    for i in stride(from:2,to:p.count,by:2) { path.line(to:NSPoint(x:p[i],y:p[i+1])) }
    if width==0 { path.close(); color.setFill();path.fill() }
    else { color.setStroke();path.lineWidth=width;path.lineJoinStyle = .round;path.stroke() }
}
func label(_ s:String,_ x:Double,_ y:Double,_ w:Double,_ h:Double,_ color:C=white,_ hindi:Bool=false) {
    let font = NSFont(name:hindi ? "DevanagariSangamMN-Bold":"HelveticaNeue-CondensedBold",size:60)!
    let str=NSAttributedString(string:s,attributes:[.font:font,.foregroundColor:color])
    let ln = CTLineCreateWithAttributedString(str)
    let b=CTLineGetBoundsWithOptions(ln,[.useGlyphPathBounds])
    let sy=h/b.height, sx=min(sy,w/b.width)
    c.saveGState()
    c.translateBy(x:x+(w-b.width*sx)/2-b.minX*sx,y:y+h+b.minY*sy)
    c.scaleBy(x:sx,y:-sy)
    c.textMatrix = .identity
    c.textPosition = .zero
    CTLineDraw(ln,c)
    c.restoreGState()
}
let names=[
 ("Old City","पुराना शहर"),("Suryanagar","सूर्यनगर"),("Port Bandar","पोर्ट बंदर"),("Pahadi Hills","पहाड़ी हिल्स"),
 ("Jungle reserve","आरक्षित वन"),("Lake","झील"),("Dam","बाँध"),("Hill fort","पहाड़ी किला"),
 ("Farmland","कृषि क्षेत्र"),("Beach island","समुद्र तट द्वीप"),("Stadium","स्टेडियम"),("Industrial area","औद्योगिक क्षेत्र"),
 ("Airport","हवाई अड्डा"),("Southern islands","दक्षिणी द्वीपसमूह"),("Lighthouse","प्रकाश स्तंभ"),("Waterfall","झरना"),
 ("Runway","रनवे"),("Wetlands","आर्द्रभूमि"),("Fishing village","मछुआरों का गाँव")]
rect(0,0,1024,1024,green)
for (i,pair) in names.enumerated() {
    let x=Double(i%4)*256,y=Double(i/4)*88
    label(pair.1,x+9,y+6,238,36,white,true)
    label(pair.0.uppercased(),x+9,y+49,238,31)
}
for i in 0...9 { label(String(i),Double(i)*40+6,448,28,40) }
label("km",450,453,57,28)
for i in 0..<5 {
    c.saveGState();c.translateBy(x:Double(544+i*64),y:472)
    if i==1 || i==4 { c.scaleBy(x:-1,y:1) }
    if i<2 { line([16,20,16,-6,-8,-6],white,10);line([-22,-6,-3,-22,-3,10],white) }
    else {
        if i>2 {c.rotate(by:-Double.pi/4)}
        line([0,22,0,-9],white,10);line([0,-23,-16,-4,16,-4],white)
    }
    c.restoreGState()
}
for (i,color) in [rgb(0xff292a),rgb(0xffb009),rgb(0x10d673),rgb(0x252e31)].enumerated() {
    let x=Double(856+40*i)
    rect(x,440,40,56,black)
    dot(x+20,468,18,color);dot(x+16,461,4,C.white.withAlphaComponent(0.32))
}
func person(_ x:Double,_ y:Double,_ s:Double) {
    c.saveGState(); c.translateBy(x:x,y:y);c.scaleBy(x:s,y:s)
    dot(1,-10,3.2,black);line([0,-6,-2,2,6,11],black,4)
    line([-2,2,-9,10],black,3.5);line([-9,-1,0,-6,7,0],black,3);c.restoreGState()
}
for i in 0..<3 {
    let x = Double(768+72*i)
    rect(x,352,72,72,red);dot(x+36,388,28,white)
    label(String(30+10*i),x+14,375,44,26,black)
}
for i in 0..<14 {
    c.saveGState(); c.translateBy(x:Double(i*72),y:496)
    rect(0,0,72,72,white)
    if i==0 || i==11 {
        rect(0,0,72,72,red);dot(36,36,28,i==0 ? white:blue)
        if i==0 {label("60",14,23,44,26,black)} else {line([14,14,58,58],red,7)}
    } else if i==1 {
        rect(0,0,72,72,red); label("STOP",9,24,54,23)
    } else if i==2 {
        rect(0,0,72,72,red);line([13,8,59,8,36,53],white)
    } else if i<11 {
        rect(0,0,72,72,red);line([36,14,11,64,61,64],white)
        switch i {
        case 3,4:
            if i==4 {c.translateBy(x:72,y:0);c.scaleBy(x:-1,y:1)}
            line([42,58,42,41,34,41],black,5);line([27,41,36,33,36,49],black)
        case 5: line([36,31,36,58],black,5);line([26,43,46,43],black,5)
        case 6:
            c.translateBy(x:36,y:47)
            for _ in 0..<3 {line([-9,-5,-4,-10,4,-10],black,3);line([8,-10,2,-14,2,-6],black); c.rotate(by:2*Double.pi/3)}
        case 7: person(32,44,1);person(43,50,0.7)
        case 8:
            rect(25,43,19,10,black,4);dot(46,44,4,black);line([44,43,43,37,47,42,51,37,49,45],black)
            for x in [27.0,32.0,39.0,43.0] {line([x,51,x-1,59],black,2.5)}
            line([26,44,22,49],black,2)
        case 9:
            person(36,43,0.9)
            for x in stride(from:21.0,to:54,by:6){line([x,61,x+3,55],black,3)}
        default:
            for x in [-1.0,1.0] {line([36+x*11,59,36+x*6,51,36+x*6,39,36+x*9,33],black,3.5)}
        }
    } else {
        rect(0,0,72,72,blue);rect(6,6,60,60,white,3)
        if i==12 {
            rect(18,16,24,38,black,3);rect(22,20,16,11,white)
            rect(14,54,32,4,black)
            line([42,36,47,36,47,49,53,49,53,26,46,19],black,4)
        } else {
            for x in [18.0,24.0,30.0] {line([x,15,x,32,24,34],black,3)}
            line([24,31,24,58],black,4);line([43,58,43,22,50,14,50,37,43,37],black,4)
        }
    }
    c.restoreGState()
}
rect(0,568,196,196,white);rect(5,573,186,186,green,7)
for i in 0..<3 {
    let y=Double(i*62+604)
    if i>0 { rect(4,y-32,188,2,white) }
    dot(143,y,27,red);dot(143,y,22,white)
    label(["80","60","50"][i],126,y-12,34,24,black)
    if i==0 {line([23,y,32,y-14,65,y-14,79,y,89,y+1,89,y+11,15,y+11,15,y],white);line([32,y,37,y-10,63,y-10,72,y],green)}
    if i==1 {rect(15,y-16,74,27,white,4); for j in 0..<5 {rect(Double(20+j*14),y-12,10,11,green)}}
    if i==2 {rect(13,y-15,46,25,white);line([62,y-10,79,y-10,91,y,91,y+10,62,y+10],white);rect(66,y-6,11,7,green)}
    for x in [30.0,73.0] {dot(x,y+11,7,green);dot(x,y+11,4,white)}
}
rect(200,568,180,96,white);rect(204,572,172,88,green,9)
rect(384,568,88,132,amber)
for j in 0...1 {
    let k=Double(j*5)
    line([391+k,581+k,418,581+k,428,575+k,438,581+k,465-k,581+k,465-k,667-k,454-k,681-k,428,693-k,402+k,681-k,391+k,667-k],j==0 ? black:amber)
}
label("AW",401,596,54,26,black);label("27",401,630,54,37,black)
// Toll plaza uses the same centre plate in place of a direction legend.
rect(0,768,160,56,white)
rect(4,771,152,50,green,5)
label("टोल",13,780,59,28,white,true)
label("Toll",84,784,62,24)
try bitmap.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:"tmp/hwy/lettering.png"))
