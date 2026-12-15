// Crops a PNG to a rectangle in its own pixels: swift crop.swift in.png out.png <x> <y> <w> <h>
// sips --cropOffset ignores the offset and crops from the centre, so this replaces it.
import Foundation
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

func fail(_ message: String) -> Never {
    FileHandle.standardError.write(Data("crop.swift: \(message)\n".utf8))
    exit(1)
}

let args = CommandLine.arguments
guard args.count == 7 else { fail("usage: swift crop.swift in.png out.png <x> <y> <w> <h>") }
let (input, output) = (args[1], args[2])
let numbers = args[3...6].map { Int($0) }
guard numbers.allSatisfy({ $0 != nil }) else { fail("x, y, w and h must be whole numbers") }
let (x, y, w, h) = (numbers[0]!, numbers[1]!, numbers[2]!, numbers[3]!)
guard x >= 0, y >= 0, w > 0, h > 0 else { fail("x and y must be 0 or more, w and h above 0") }

guard let source = CGImageSourceCreateWithURL(URL(fileURLWithPath: input) as CFURL, nil),
      let image = CGImageSourceCreateImageAtIndex(source, 0, nil)
else { fail("can't read an image from \(input)") }
guard x + w <= image.width, y + h <= image.height else {
    fail("crop \(x),\(y) \(w)x\(h) falls outside \(input) (\(image.width)x\(image.height))")
}
guard let cropped = image.cropping(to: CGRect(x: x, y: y, width: w, height: h)) else { fail("crop failed") }
guard let destination = CGImageDestinationCreateWithURL(
    URL(fileURLWithPath: output) as CFURL, UTType.png.identifier as CFString, 1, nil)
else { fail("can't write to \(output)") }
CGImageDestinationAddImage(destination, cropped, nil)
guard CGImageDestinationFinalize(destination) else { fail("couldn't finish writing \(output)") }
