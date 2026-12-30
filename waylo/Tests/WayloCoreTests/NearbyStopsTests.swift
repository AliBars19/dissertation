import Testing
import WayloCore

   

@Test func nearbyStopsMatch() throws {
    let network: TubeNetwork = try getTestNetwork()

    let central: TubeLine = try #require(findTubeLine(2,network))
    let victoria: TubeLine = try #require(findTubeLine(10,network))

    #expect(nearbyStops("OXC", central) == ["LGT", "MBA", "BND", "OXC", "TCR", "HBN", "CHL"])
    #expect(nearbyStops("BXN", victoria).count == 4)

}