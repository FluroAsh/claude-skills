// Crops a PNG to a rectangle in its own pixels: swift crop.swift in.png out.png <x> <y> <w> <h>
// sips --cropOffset ignores the offset and crops from the centre, so this replaces it.
import Foundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers
let a = CommandLine.arguments
let (inp, out) = (a[1], a[2]); let x = Int(a[3])!, y = Int(a[4])!, w = Int(a[5])!, h = Int(a[6])!
let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: inp) as CFURL, nil)!
let img = CGImageSourceCreateImageAtIndex(src, 0, nil)!
let c = img.cropping(to: CGRect(x: x, y: y, width: w, height: h))!
let dst = CGImageDestinationCreateWithURL(URL(fileURLWithPath: out) as CFURL, UTType.png.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(dst, c, nil); CGImageDestinationFinalize(dst)
