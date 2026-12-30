import SwiftUI
import WayloCore

struct LineCardView: View{

    let card: LineCard
    let names: [String : String]
    @Binding var selectedDirection: SelectedDirection?

    var body: some View{
        VStack(alignment: .leading){
            Text(lineName(card.line))
                .bold()
                .foregroundStyle(lineTextColour(card.line))
                .padding(8)
                .frame(maxWidth: .infinity, alignment: .leading)
                .background(lineColour(card.line))

            ForEach(card.directions.indices, id: \.self){ j in

                if selectedDirection == nil || selectedDirection?.directionName == card.directions[j].direction {
                    VStack(alignment: .leading){
                        HStack{
                            Text("\(card.directions[j].direction)")
                                .fontWeight(.semibold)
                            Spacer()
                            Text("TfL says")
                                .font(.caption)
                                .foregroundStyle(.secondary)
                                .frame(width: 60, alignment: .trailing)

                            Text("Likely")
                                .font(.caption)
                                .foregroundStyle(.secondary)
                                .frame(width: 60, alignment: .trailing)
                        }        
                        .padding(.horizontal, 8)
        

                    ForEach(card.directions[j].trains.indices, id: \.self){ k in

                        HStack {
                            Text(destinationText(card.directions[j].trains[k].destination, names))
                            Spacer()
                            Text(arrivalText(card.directions[j].trains[k].secondsToArrival))
                                .frame(width: 60, alignment: .trailing)

                            Text(likelyText(card.directions[j].trains[k].likelySecondsToArrival))
                                .frame(width: 60, alignment: .trailing)
                                
                        }
                        .padding(.horizontal, 8)      
                    }
                    }
                    .contentShape(Rectangle())
                    .onTapGesture{
                        selectedDirection = SelectedDirection(line: card.line, directionName: card.directions[j].direction)               
                    }
                }
            }
        }
        .clipShape(RoundedRectangle(cornerRadius: 12))
        .overlay(RoundedRectangle(cornerRadius: 12.0)
            .stroke(lineColour(card.line), lineWidth: 2))        
    }
}