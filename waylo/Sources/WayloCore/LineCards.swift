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

public func lineCards(_ trains: [Arrival], _ platforms: [Int: String]) -> [LineCard]{

    let groups: [Int : [Arrival]] = Dictionary(grouping: trains, by: {$0.line})

    var cards: [LineCard] = []

    for (line,trains) in groups {
        let direc: [DirectionTrains] = splitDirections(trains, platforms)
        cards.append(LineCard(line: line, directions: direc))
    }

    return cards.sorted(by: { $0.line < $1.line})
    
}