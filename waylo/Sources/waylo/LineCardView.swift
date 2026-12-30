import SwiftUI
import WayloCore

struct LineCardView: View{

    let card: LineCard
    let names: [String : String]

    var body: some View{
        VStack(alignment: .leading){
            Text(lineName(card.line))
                .bold()
                .foregroundStyle(.white)
                .padding(8)
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(lineColour(card.line))

            ForEach(card.directions.indices, id: \.self){ j in
                        
            Text("\(card.directions[j].direction)")
            ForEach(card.directions[j].trains.indices, id: \.self){ k in

                HStack {
                    Text(destinationText(card.directions[j].trains[k].destination, names))
                    Spacer()
                    Text(arrivalText(card.directions[j].trains[k].secondsToArrival))
                                
                    }           
                }
            }
        }        
    }
}