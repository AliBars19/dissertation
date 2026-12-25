import Foundation
//aight BOOM so this is the part where we start drawing the entire tube network right. from analysis/track_cruves. it downloaded the raw 4mb file from Open street map and the python script parsed all that data so that we only keep what we need aka the individual track POINTS so where tfl has their signalling system in the tunnel we have all fo the data points of those.
//and were going to parse all of those so that on the map visually we have a nice bendy curved tunnel which is more or less where the actual tunnel is itself. some of these coding keys are mapping it from our readable code to what the text is in the file WHICH IS DERIVED from the root map.json that we did to save space and whatnot heeh. i love swift
public struct Station: Identifiable ,Decodable, Sendable {
    public let code: String 
    public let name: String
    public let lat: Double
    public let lon: Double
    public var id: String { code }
}

public struct Tunnels: Decodable, Sendable {
    public let fromStation: String
    public let toStation: String
    public let points: [[Double]]

    enum CodingKeys: String, CodingKey{
        case fromStation = "f"
        case toStation = "t"
        case points
    }
}

public struct TubeLine: Decodable, Sendable {
    public let line: Int
    public let id: String 
    public let stations: [Station] 
    public let tunnels: [Tunnels]

    enum CodingKeys: String, CodingKey {
        case line = "l"
        case id
        case stations 
        case tunnels
    }
}

public struct TubeNetwork: Decodable, Sendable {

    public let lines: [TubeLine]

}

public func resolveTubeNetwork(_ data: Data) throws -> TubeNetwork {
    
    let decoder: JSONDecoder =  JSONDecoder()
    let network: TubeNetwork = try decoder.decode(TubeNetwork.self, from: data )
    
    return network
}

public func findTubeLine(_ number: Int, _ tubenetwork: TubeNetwork)-> TubeLine? {//number in this case is what line it is 1 through to 11
    for line: TubeLine in tubenetwork.lines{
        if line.line == number{
            return line
        }

    }
    return nil
}