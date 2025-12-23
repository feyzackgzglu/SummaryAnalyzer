import Foundation

struct Scores: Codable {
    let ozgunluk: Int
    let anlama: Int
    let kapsam: Int
    let dilbilgisi: Int
}

struct AnalysisResult: Codable {
    let detected_book: String
    let scores: Scores
    let feedback: [String]
}

class AnalysisService: ObservableObject {
    @Published var result: AnalysisResult?
    @Published var isLoading = false
    @Published var errorMessage: String?

    func analyzeSummary(text: String) {
        guard let url = URL(string: "http://127.0.0.1:5001/analyze") else { return }

        self.isLoading = true
        self.errorMessage = nil
        self.result = nil

        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")

        let body: [String: Any] = ["summary": text]
        request.httpBody = try? JSONSerialization.data(withJSONObject: body)

        URLSession.shared.dataTask(with: request) { data, response, error in
            DispatchQueue.main.async {
                self.isLoading = false
            }

            if let error = error {
                DispatchQueue.main.async {
                    self.errorMessage = "Hata: \(error.localizedDescription)"
                }
                return
            }

            guard let data = data else { return }

            do {
                let decodedResult = try JSONDecoder().decode(AnalysisResult.self, from: data)
                DispatchQueue.main.async {
                    self.result = decodedResult
                }
            } catch {
                DispatchQueue.main.async {
                    self.errorMessage = "Veri okunamadı."
                }
            }
        }.resume()
    }
}
