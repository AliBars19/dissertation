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
        VStack{
            Text(station.name)
            if cards.isEmpty {
                Text("No arrival information")
            }
            else{
                ForEach(cards.indices, id: \.self){ i in
                
                    Text(lineName(cards[i].line))
                    ForEach(cards[i].directions.indices, id: \.self){ j in
                        
                        Text("\(cards[i].directions[j].direction)")
                        ForEach(cards[i].directions[j].trains.indices, id: \.self){ k in

                            HStack {
                                Text(arrivalText(cards[i].directions[j].trains[k].secondsToArrival))
                                Text(destinationText(cards[i].directions[j].trains[k].destination, names))
                            }           
                        }
                    }
                }
            }
        }
    }
}