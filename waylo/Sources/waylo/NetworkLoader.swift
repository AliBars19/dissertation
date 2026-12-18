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