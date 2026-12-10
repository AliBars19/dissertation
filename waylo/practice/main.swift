import Foundation

enum TrainState: Int, Codable {
    case between = 1
    case arriving = 2
    case at = 3
    case departed = 4
}

struct Train: Codable {
    let vehicle: String
    let state: TrainState
    let fromStation: String
    let toStation: String?
    let secondsToArrival: Int?
    let usualRun: Int?
    let destination: String?
    let likely: Int?

    enum CodingKeys: String, CodingKey {
        case vehicle = "v"
        case state = "s"
        case fromStation = "f"
        case toStation = "t"
        case secondsToArrival = "a"
        case usualRun = "r"
        case destination = "d"
        case likely = "k"
    }
}

struct LineTrains: Codable {
    let timestamp: Date
    let line: Int
    let trains: [Train]

    enum CodingKeys: String, CodingKey {
        case timestamp = "ts"
        case line = "l"
        case trains = "tr"
    }
}

let start: Date = Date()

let path: String = CommandLine.arguments[1]
let data: Data = try Data(contentsOf: URL(fileURLWithPath: path))
let decoder: JSONDecoder = JSONDecoder()

decoder.dateDecodingStrategy = .iso8601

let line: LineTrains = try decoder.decode(LineTrains.self, from: data)

print(line.timestamp)
print(line.line)
print(line.trains.count)

for train: Train in line.trains{
    let to: String = train.toStation ?? "terminus"

    if let a: Int = train.secondsToArrival, let r: Int = train.usualRun {
        let frac: Double = fraction(secondsToArrival: Double(a), averageTime: Double(r))
        print(train.vehicle, train.fromStation, "->", to,frac)
    }
    else{
        print(train.vehicle, train.fromStation, "->", to ,"no times")
    }
}

var counts: [TrainState : Int] = [:]

for train: Train in line.trains{
    counts[ train.state , default: 0] += 1
}

print(counts)

print(Date().timeIntervalSince(start))