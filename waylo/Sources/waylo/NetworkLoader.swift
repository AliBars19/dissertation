import Foundation
import WayloCore

func loadTubeNetwork() -> TubeNetwork? {

    guard let networkURL : URL = Bundle.main.url(forResource: "network", withExtension: "json") else {
        print("network could not be found on device")
        return nil
    }

    guard let data: Data = try? Data(contentsOf: networkURL) else {
        print("Data corrupted, not resolved")
        return nil
    }

    guard let network: TubeNetwork = try? resolveTubeNetwork(data) else {
        print("Data resolved but tube network could not be resolved, can be due to possible corrupt data")
        return nil
    }

    return network
}

func loadArrivals (_ code: String) -> StationArrivals?{

    guard let arrivalsURL: URL = Bundle.main.url(forResource: "arrivals-\(code)", withExtension: "json") else {
        print("oxc arrivals couldnt be found on device")
        return nil
    }

    guard let data: Data = try? Data(contentsOf: arrivalsURL) else {
        print("data corrupted gang")
        return nil
    }

    guard let arrivals: StationArrivals = try? resolveArrivals(data) else {
        print("arrivals couldnt be resolved")
        return nil
    }

    return arrivals
}

func loadPlatforms() -> [Int: String] {
    
    guard let platformURL : URL = Bundle.main.url(forResource: "platforms", withExtension: "json") else {//copied from above
        print("platform could not be found on device")
        return [:]// returning this instead of nil because you should still be able to safely use the app without it
    }
    
    guard let data: Data = try? Data(contentsOf: platformURL) else {
        print("Data corrupted, not resolved")
        return [:]
    }

    guard let platform: [Int: String] = try? resolvePlatforms(data) else {
        print("platforms couldnt be resolved")
        return [:]
    }

    return platform
}