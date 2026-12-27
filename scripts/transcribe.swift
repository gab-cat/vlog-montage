// Words with start times, on-device (macOS 26+ SpeechTranscriber, no download when en-US is installed).
//   swift transcribe.swift <audio.wav>     (16 kHz mono works; use it to time talk lines and lyrics)
// Singing over a loud mix is misheard; transcribe the voice alone, or the mix after ducking.
import Foundation
import Speech
import AVFoundation
let url = URL(fileURLWithPath: CommandLine.arguments[1])
let locale = Locale(identifier: "en-US")
let installed = await SpeechTranscriber.installedLocales
print("installed:", installed.map { $0.identifier(.bcp47) })
guard installed.contains(where: { $0.identifier(.bcp47) == "en-US" }) else { print("en-US model not installed"); exit(2) }
let transcriber = SpeechTranscriber(locale: locale, transcriptionOptions: [], reportingOptions: [], attributeOptions: [.audioTimeRange])
let analyzer = SpeechAnalyzer(modules: [transcriber])
let file = try AVAudioFile(forReading: url)
let collect = Task { () -> [String] in
    var out: [String] = []
    for try await r in transcriber.results {
        var line = ""
        for run in r.text.runs {
            let w = String(r.text[run.range].characters)
            if let tr = run.audioTimeRange { line += String(format: "[%.2f]", tr.start.seconds) }
            line += w
        }
        out.append(line)
    }
    return out
}
try await analyzer.start(inputAudioFile: file, finishAfterFile: true)
for l in try await collect.value { print(l) }
