import SwiftUI
import WayloCore

struct StationSheet: View {
    
    let station: Station
    private let trains: [Arrival]

    init(station: Station){
        self.station = station

        if let loadedArrivals: StationArrivals = loadArrivals(station.code){
            trains = loadedArrivals.arrivals.sorted(by: {$0.secondsToArrival<$1.secondsToArrival})
        }
        else {
            print("loading arrivals failed gang")
            trains = []
        }
    }

    var body: some View {
        VStack{
            Text(station.name)
            if trains.isEmpty {
                Text("No arrival information")
            }
            else{
                ForEach(trains.indices, id: \.self){ i in
                    Text("\(trains[i].secondsToArrival) seconds to arrival")
                }
            }
        }
    }
}