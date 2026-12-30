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

public func arrivalText(_ seconds: Int) -> String {
    let mins = (seconds + 30) / 60

    if(seconds < 30){
        return "Due"
    }

    return "\(mins) min"
}

public func platformDirection(_ platform: String) -> String {
    if platform.isEmpty{
        return "Not Available"
    }
    
    let direction: String = platform
                                .components(separatedBy: "Platform")[0]
                                .trimmingCharacters(in: CharacterSet(charactersIn: " -"))

    if direction.isEmpty{
        return platform
    }

    return direction
}

public func destinationText(_ code: String?, _ names: [String: String]) -> String {
    guard let stationcode: String = code else {
        return "Check front of train"
    }

    if let result: String = names[stationcode]{
        return result
    }
    else{
        return stationcode
    }
}

public func likelyText(_ seconds: Int?) -> String {
    guard let likely: Int = seconds else {
        return "-"
    }

    return arrivalText(likely) 
}