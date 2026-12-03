import SwiftUI
import WayloCore   //weird ahh intelisense

private let frac: Double = fraction(secondsToArrival: 30, averageTime: 90)

struct ContentView: View {
    var body: some View {
        VStack {
            Image(systemName: "globe")
                .imageScale(.large)
                .foregroundStyle(.tint)
            Text("\(frac) is how long there is to arrival")
        }
        .padding()
    }
}
