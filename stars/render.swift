// render <size> <folder>: turns every .svg in the folder into a .png of that size
import AppKit
let size = Int(CommandLine.arguments[1])!, dir = URL(fileURLWithPath: CommandLine.arguments[2])
for f in try FileManager.default.contentsOfDirectory(at: dir, includingPropertiesForKeys: nil) where f.pathExtension == "svg" {
    guard let img = NSImage(contentsOf: f), let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: size, pixelsHigh: size,
        bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)
    else { print("cannot draw \(f.path)"); exit(1) }
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    NSGraphicsContext.current!.imageInterpolation = .high
    img.draw(in: NSRect(x: 0, y: 0, width: size, height: size))
    try rep.representation(using: .png, properties: [:])!.write(to: f.deletingPathExtension().appendingPathExtension("png"))
}
