import Testing
import Foundation
import WayloCore

func getTestNetwork() throws -> TubeNetwork {
    let data: Data = try Data(contentsOf: URL(filePath: "dissertation/waylo/Resources/network.json"))
    let network: TubeNetwork = try resolveTubeNetwork(data)
    print("[TEST TUBENETWORK]: Tube network resolved")
    return network
}   

@Test func victoriaLine() throws {//regular test nothing too crazy
    let network: TubeNetwork = try getTestNetwork()
    let victoria: TubeLine = try #require(findTubeLine(10,network))

    
}

@Test func withinTubeNetworkBounds() throws {
    let network: TubeNetwork = try getTestNetwork()

}

@Test func loadTesting() throws{
    let network: TubeNetwork = try getTestNetwork()

}

@Test func NaNtest() throws {
    let network: TubeNetwork = try getTestNetwork()
    
}