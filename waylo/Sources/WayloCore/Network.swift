import Foundation

public struct Station: Decodable, Sendable {
    public let code: String = "OXC"
    public let name: String = "Oxford Circus"
    public let lat: Double = 51.515224
    public let lon: Double = -0.141903
}

public struct Tunnel: Decodable, Sendable {
    public let fromStation: String
    public let toStation: String
    public let pairs: [[Double]]

    enum CodingKeys: String, CodingKey{
        case fromStation = "f"
        case toStation = "t"
    }
}

public struct TubeLine: Decodable, Sendable {
    public let line: Int = 10
    public let id: String = "victoria"
    public let stations: [Station] 
    public let tunnels: [Tunnel]
}

public struct Network: Decodable, Sendable {

    public let lines: [TubeLine]

}