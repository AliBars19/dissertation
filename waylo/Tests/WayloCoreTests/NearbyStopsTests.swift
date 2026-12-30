import Testing
import WayloCore

   

@Test func nearbyStopsMatch() throws {
    let network: TubeNetwork = try getTestNetwork()

    let central: TubeLine = try #require(findTubeLine(2,network))
    let victoria: TubeLine = try #require(findTubeLine(10,network))

    #expect(nearbyStops("OXC", central) == ["LGT", "MBA", "BND", "OXC", "TCR", "HBN", "CHL"])
    #expect(nearbyStops("BXN", victoria).count == 4)

}

@Test func surroundingAreaMatches() throws {
    let network: TubeNetwork = try getTestNetwork()
    
    let central: TubeLine = try #require(findTubeLine(2, network))

    let stops: Set<String> = nearbyStops("OXC", central)
    let area: MapArea = try #require(surroundingArea(stops, central.stations))

    #expect(abs(area.centreLat - 51.515005) < 0.0001)
    #expect(abs(area.centreLon - -0.144075) < 0.0001)
    #expect(surroundingArea([], central.stations) == nil)
}