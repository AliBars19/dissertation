import Foundation

public struct DirectionTrains: Sendable {
    public let direction: String
    public let trains: [Arrival]
}

public struct LineCard: Sendable {
    public let line: Int
    public let directions: [DirectionTrains]
}

public func splitDirections(_ trains: [Arrival], _ platforms: [Int:String]) -> [DirectionTrains] {
    
    let groups: [String : [Arrival]] = Dictionary(grouping: trains, by: { platformDirection(platforms[$0.platform] ?? "")})

    var trainlist: [DirectionTrains] = []

    for (direction , trains) in groups {
        trainlist.append(DirectionTrains(direction: direction, trains: trains.sorted(by: {$0.secondsToArrival < $1.secondsToArrival})))
    }

    return trainlist.sorted(by: {$0.direction < $1.direction} )
}