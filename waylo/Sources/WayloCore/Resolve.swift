import Foundation

public func resolveTubeNetwork(_ data: Data) throws -> TubeNetwork {
    
    let decoder: JSONDecoder =  JSONDecoder()
    let network: TubeNetwork = try decoder.decode(TubeNetwork.self, from: data )
    
    return network
}

public func resolveArrivals(_ data: Data) throws -> StationArrivals {

    let decoder: JSONDecoder = JSONDecoder()
    let arrivals: StationArrivals = try decoder.decode(StationArrivals.self , from: data)

    return arrivals
}

public func resolvePlatforms(_ data: Data) throws -> [Int: String]{

    let decoder: JSONDecoder = JSONDecoder()
    let platforms: [Int: String] = try decoder.decode([Int:String].self, from: data)

    return platforms
}