import SwiftUI

struct ContentView: View {
    @State private var summaryText: String = ""
    @StateObject private var analysisService = AnalysisService()
    @State private var isAnimating = false

    var body: some View {
        ZStack {
            // Background Mesh Gradient
            LinearGradient(gradient: Gradient(colors: [Color(hex: "0F0C29"), Color(hex: "302B63"), Color(hex: "24243E")]), startPoint: .topLeading, endPoint: .bottomTrailing)
                .ignoresSafeArea()
            
            GeometryReader { geo in
                Circle()
                    .fill(Color.purple.opacity(0.3))
                    .frame(width: 300, height: 300)
                    .blur(radius: 80)
                    .offset(x: isAnimating ? geo.size.width * 0.5 : -50, y: isAnimating ? 50 : geo.size.height * 0.7)
                
                Circle()
                    .fill(Color.blue.opacity(0.3))
                    .frame(width: 250, height: 250)
                    .blur(radius: 70)
                    .offset(x: isAnimating ? -50 : geo.size.width * 0.6, y: isAnimating ? geo.size.height * 0.6 : 100)
            }
            .onAppear {
                withAnimation(.easeInOut(duration: 10).repeatForever(autoreverses: true)) {
                    isAnimating.toggle()
                }
            }

            ScrollView {
                VStack(spacing: 25) {
                    // Header
                    HStack {
                        VStack(alignment: .leading, spacing: 5) {
                            Text("Summary Analyzer")
                                .font(.system(size: 28, weight: .bold, design: .rounded))
                                .foregroundColor(.white)
                            Text("AI-Powered Analysis of Book Summaries")
                                .font(.subheadline)
                                .foregroundColor(.white.opacity(0.7))
                        }
                        Spacer()
                        Image(systemName: "sparkles")
                            .font(.title)
                            .foregroundColor(.purple)
                    }
                    .padding(.top, 20)
                    .padding(.horizontal)

                    // Input Card
                    VStack(alignment: .leading, spacing: 12) {
                        
                          
                        
                        ZStack(alignment: .topLeading) {
                            if summaryText.isEmpty {
                                Text("Buraya özetinizi girin...")
                                    .foregroundColor(.white.opacity(0.3))
                                    .padding(.top, 8)
                                    .padding(.leading, 5)
                            }
                            TextEditor(text: $summaryText)
                                .scrollContentBackground(.hidden)
                                .foregroundColor(.white)
                                .frame(height: 180)
                        }
                        
                        Button(action: {
                            hideKeyboard()
                            analysisService.analyzeSummary(text: summaryText)
                        }) {
                            HStack {
                                if analysisService.isLoading {
                                    ProgressView()
                                        .tint(.white)
                                } else {
                                    Text("Analiz Et")
                                        .fontWeight(.bold)
                                    Image(systemName: "arrow.right.circle.fill")
                                }
                            }
                            .frame(maxWidth: .infinity)
                            .padding()
                            .background(
                                LinearGradient(colors: [.purple, .blue], startPoint: .leading, endPoint: .trailing)
                            )
                            .foregroundColor(.white)
                            .cornerRadius(15)
                            .shadow(color: .blue.opacity(0.3), radius: 10, x: 0, y: 5)
                        }
                        .disabled(summaryText.count < 10 || analysisService.isLoading)
                        .opacity(summaryText.count < 10 ? 0.6 : 1.0)
                    }
                    .padding()
                    .background(.ultraThinMaterial)
                    .clipShape(RoundedRectangle(cornerRadius: 24))
                    .overlay(
                        RoundedRectangle(cornerRadius: 24)
                            .stroke(.white.opacity(0.1), lineWidth: 1)
                    )
                    .padding(.horizontal)

                    // Results section
                    if let result = analysisService.result {
                        VStack(spacing: 20) {
                            // High Plagiarism Warning
                            if result.scores.ozgunluk < 50 {
                                HStack {
                                    Image(systemName: "exclamationmark.octagon.fill")
                                    Text("DÜŞÜK ÖZGÜNLÜK TESPİT EDİLDİ")
                                        .fontWeight(.bold)
                                }
                                .font(.caption)
                                .foregroundColor(.white)
                                .padding(.vertical, 8)
                                .frame(maxWidth: .infinity)
                                .background(Color.red.opacity(0.8))
                                .cornerRadius(10)
                            }

                            // Detected Book Title Card
                            VStack(alignment: .center, spacing: 8) {
                                Text("Tespit Edilen Kitap")
                                    .font(.caption)
                                    .foregroundColor(.white.opacity(0.6))
                                    .textCase(.uppercase)
                                
                                Text(result.detected_book)
                                    .font(.title2)
                                    .bold()
                                    .foregroundColor(.white)
                            }
                            .frame(maxWidth: .infinity)
                            .padding()
                            .background(Color.white.opacity(0.05))
                            .cornerRadius(15)

                            // Gauge Row
                            HStack(spacing: 15) {
                                ScoreGauge(title: "Özgünlük", score: result.scores.ozgunluk, color: result.scores.ozgunluk < 50 ? .red : .green)
                                ScoreGauge(title: "Anlama", score: result.scores.anlama, color: .orange)
                                ScoreGauge(title: "Kapsam", score: result.scores.kapsam, color: .blue)
                                ScoreGauge(title: "Dilbilgisi", score: result.scores.dilbilgisi, color: .purple)
                            }
                            .padding(.vertical, 10)

                            // Feedback Card
                            VStack(alignment: .leading, spacing: 12) {
                                Text("Geri Bildirimler")
                                    .font(.headline)
                                    .foregroundColor(.white)
                                
                                ForEach(result.feedback, id: \.self) { item in
                                    HStack(alignment: .top, spacing: 10) {
                                        // Dynamic Icon Logic
                                        if item.contains("⚠️") || item.contains("kaçırmış") || item.contains("kurallarına") || item.contains("yetersiz") {
                                            Image(systemName: "exclamationmark.circle.fill")
                                                .foregroundColor(.orange)
                                        } else if item.contains("✨") || item.contains("mükemmel") || item.contains("genel") {
                                            Image(systemName: "checkmark.circle.fill")
                                                .foregroundColor(.green)
                                        } else {
                                            Image(systemName: "info.circle.fill")
                                                .foregroundColor(.blue)
                                        }
                                        
                                        Text(item.replacingOccurrences(of: "⚠️ ", with: "").replacingOccurrences(of: "✨ ", with: "").replacingOccurrences(of: "📌 ", with: ""))
                                            .font(.subheadline)
                                            .foregroundColor(.white.opacity(0.8))
                                    }
                                    .padding(.vertical, 4)
                                }
                            }
                            .padding()
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .background(Color.white.opacity(0.05))
                            .cornerRadius(15)
                        }
                        .padding()
                        .background(.ultraThinMaterial)
                        .clipShape(RoundedRectangle(cornerRadius: 24))
                        .overlay(
                            RoundedRectangle(cornerRadius: 24)
                                .stroke(result.scores.ozgunluk < 50 ? .red.opacity(0.5) : .white.opacity(0.1), lineWidth: 2)
                        )
                        .padding(.horizontal)
                        .transition(.asymmetric(insertion: .move(edge: .bottom).combined(with: .opacity), removal: .opacity))
                    } else if let error = analysisService.errorMessage {
                        Text(error)
                            .foregroundColor(.red)
                            .padding()
                            .background(.ultraThinMaterial)
                            .cornerRadius(10)
                            .padding(.horizontal)
                    }
                }
                .padding(.bottom, 30)
            }
        }
        .preferredColorScheme(.dark)
    }
    
    private func hideKeyboard() {
        UIApplication.shared.sendAction(#selector(UIResponder.resignFirstResponder), to: nil, from: nil, for: nil)
    }
}

struct ScoreGauge: View {
    let title: String
    let score: Int
    let color: Color
    
    @State private var innerScore: Double = 0
    
    var body: some View {
        VStack(spacing: 8) {
            ZStack {
                Circle()
                    .stroke(Color.white.opacity(0.1), lineWidth: 6)
                
                Circle()
                    .trim(from: 0, to: innerScore / 100.0)
                    .stroke(
                        AngularGradient(gradient: Gradient(colors: [color.opacity(0.6), color]), center: .center),
                        style: StrokeStyle(lineWidth: 6, lineCap: .round)
                    )
                    .rotationEffect(.degrees(-90))
                
                VStack(spacing: 0) {
                    Text("\(Int(innerScore))")
                        .font(.system(size: 16, weight: .bold, design: .rounded))
                        .foregroundColor(.white)
                    Text("%")
                        .font(.system(size: 8))
                        .foregroundColor(.white.opacity(0.5))
                }
            }
            .frame(width: 60, height: 60)
            
            Text(title)
                .font(.system(size: 10, weight: .medium))
                .foregroundColor(.white.opacity(0.6))
        }
        .onAppear {
            withAnimation(.easeOut(duration: 1.5)) {
                innerScore = Double(score)
            }
        }
    }
}

extension Color {
    init(hex: String) {
        let hex = hex.trimmingCharacters(in: CharacterSet.alphanumerics.inverted)
        var int: UInt64 = 0
        Scanner(string: hex).scanHexInt64(&int)
        let a, r, g, b: UInt64
        switch hex.count {
        case 3: // RGB (12-bit)
            (a, r, g, b) = (255, (int >> 8) * 17, (int >> 4 & 0xF) * 17, (int & 0xF) * 17)
        case 6: // RGB (24-bit)
            (a, r, g, b) = (255, int >> 16, int >> 8 & 0xFF, int & 0xFF)
        case 8: // ARGB (32-bit)
            (a, r, g, b) = (int >> 24, int >> 16 & 0xFF, int >> 8 & 0xFF, int & 0xFF)
        default:
            (a, r, g, b) = (1, 1, 1, 0)
        }

        let redVal = Double(r) / 255
        let greenVal = Double(g) / 255
        let blueVal = Double(b) / 255
        let opacityVal = Double(a) / 255

        self.init(
            .sRGB,
            red: redVal,
            green: greenVal,
            blue: blueVal,
            opacity: opacityVal
        )
    }
}

struct ContentView_Previews: PreviewProvider {
    static var previews: some View {
        ContentView()
    }
}
