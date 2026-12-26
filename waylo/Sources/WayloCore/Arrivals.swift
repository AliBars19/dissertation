import Foundation

public struct Arrival: Decodable, Sendable {
    public let vehicle: String
    public let line: Int
    public let platform: Int
    public let destination: String?
    public let secondsToArrival: Int
    public let likelySecondsToArrival: Int?
    public let note: String?

    enum CodingKeys: String, CodingKey {
        case vehicle = "v"
        case line = "l"
        case platform = "p"
        case destination = "d"
        case secondsToArrival = "a"
        case likelySecondsToArrival = "k"
        case note = "n"
    }
}

public struct StationArrivals: Decodable, Sendable{
    public let tflTimestamp: String
    public let station: String
    public let arrivals: [Arrival]

    enum CodingKeys: String , CodingKey {
        case tflTimestamp = "ts"
        case station = "st"
        case arrivals = "ar"
    }
}

public func resolveArrivals(_ data: Data) throws -> StationArrivals {

    let decoder: JSONDecoder = JSONDecoder()
    let arrivals: StationArrivals = try decoder.decode(StationArrivals.self , from: data)

    return arrivals
}

public func arrivalText(_ seconds: Int) -> String {
    let mins = (seconds + 30) / 60

    if(seconds < 30){
        return "Due"
    }

    return "\(mins) min"
}