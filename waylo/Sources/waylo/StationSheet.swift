import SwiftUI
import WayloCore

struct StationSheet: View {
    
    let station: Station
    private let cards: [LineCard]
    private let names: [String: String]
    @Binding var selectedDirection: SelectedDirection?

    init(station: Station, names: [String:String], selectedDirection: Binding<SelectedDirection?>){
        self.station = station
        self.names = names
        self._selectedDirection = selectedDirection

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
                if(selectedDirection != nil){
                    Button("Back", systemImage: "chevron.left") {
                        selectedDirection = nil
                    }
                }
                Text(station.name)
                    .font(.title2)
                    .bold()
                if cards.isEmpty {
                    Text("No arrival information")
                }
                else{
                    ForEach(cards.indices, id: \.self){ i in
                        if selectedDirection == nil || selectedDirection?.line == cards[i].line {
                            LineCardView(card:cards[i] , names: names, selectedDirection: $selectedDirection)
                        }
                    }
                }
            }.padding()
        }
        
    }
}