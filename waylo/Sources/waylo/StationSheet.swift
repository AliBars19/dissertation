import SwiftUI
import WayloCore

struct StationSheet: View {
    
    let station: Station
    private let cards: [LineCard]
    private let names: [String: String]

    init(station: Station, names: [String:String]){
        self.station = station
        self.names = names

        if let loadedArrivals: StationArrivals = loadArrivals(station.code){
            let loadedPlatforms: [Int: String] = loadPlatforms()

            cards = lineCards(loadedArrivals.arrivals, loadedPlatforms)
        }
        else {
            print("loading arrivals failed gang")
            cards = []
        }
    }

    var body: some View {
        ScrollView{
            VStack(alignment: .leading, spacing: 12){
                Text(station.name)
                    .font(.title2)
                    .bold()
                if cards.isEmpty {
                    Text("No arrival information")
                }
                else{
                    ForEach(cards.indices, id: \.self){ i in
                        LineCardView(card:cards[i] , names: names)
                    }
                }
            }.padding()
        }
        
    }
}