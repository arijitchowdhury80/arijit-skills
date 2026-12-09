import Foundation
import ImageIO
import Vision

struct TextBox: Encodable {
    let text: String
    let confidence: Float
    let x: Double
    let y: Double
    let width: Double
    let height: Double
}

struct FrameResult: Encodable {
    let observations: [TextBox]
    let error: String?
}

var results: [String: FrameResult] = [:]
for path in CommandLine.arguments.dropFirst() {
    let url = URL(fileURLWithPath: path)
    do {
        let request = VNRecognizeTextRequest()
        request.recognitionLevel = .accurate
        request.usesLanguageCorrection = false
        let handler = VNImageRequestHandler(url: url)
        try handler.perform([request])
        let boxes = (request.results ?? []).compactMap { observation -> TextBox? in
            guard let candidate = observation.topCandidates(1).first else { return nil }
            let box = observation.boundingBox
            return TextBox(text: candidate.string, confidence: candidate.confidence,
                           x: box.minX, y: box.minY, width: box.width, height: box.height)
        }
        results[url.lastPathComponent] = FrameResult(observations: boxes, error: nil)
    } catch {
        results[url.lastPathComponent] = FrameResult(observations: [], error: String(describing: error))
    }
}
let data = try JSONEncoder().encode(results)
FileHandle.standardOutput.write(data)
