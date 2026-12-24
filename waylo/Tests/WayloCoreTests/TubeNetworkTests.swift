import Testing
import Foundation
import WayloCore

func getTestNetwork() throws -> TubeNetwork {
    let data: Data = try Data(contentsOf: URL(filePath: "Resources/network.json"))
    let network: TubeNetwork = try resolveTubeNetwork(data)
    print("[TEST TUBENETWORK]: Tube network resolved")
    return network
}   

@Test func victoriaLine() throws {//regular test nothing too crazy
    let network: TubeNetwork = try getTestNetwork()
    let victoria: TubeLine = try #require(findTubeLine(10,network))

    #expect(victoria.line == 10)
    #expect(victoria.stations.count == 16)
    #expect(victoria.stations[0].name == "Walthamstow Central")    
}


@Test func withinTubeNetworkBounds() throws {
    let network: TubeNetwork = try getTestNetwork()

    let metropolitan: TubeLine = try #require(findTubeLine(7, network))
    let northern: TubeLine = try #require(findTubeLine(8, network))
    let district: TubeLine = try #require(findTubeLine(4, network)) 

    #expect(metropolitan.stations[25].lat < 51.705606)
    #expect(metropolitan.stations[25].lon > -0.611550)

    #expect(northern.stations[30].lat > 51.401787)

    #expect(district.stations[28].lon <  0.257574)

}

@Test func loadTesting() throws{
    let network: TubeNetwork = try getTestNetwork()
    let inf: Int = Int.max

    #expect(network.lines.count == 11)
    #expect(findTubeLine(inf, network) == nil)    

}

@Test func brokenFile() throws {
    #expect(throws: (any Error).self) { 
        try resolveTubeNetwork(Data("hello".utf8))
    }    
}

@Test func exactNumOfStations() throws {
    let network: TubeNetwork = try getTestNetwork()
    let stations: [Station] = uniqueStations(network)

    #expect(stations.count == 272)
    #expect(stations.filter({$0.code == "OXC"}).count == 1)
}