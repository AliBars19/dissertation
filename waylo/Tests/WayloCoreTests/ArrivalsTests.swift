import Testing
import WayloCore
import Foundation

private func getStationArrivals() throws -> StationArrivals{
    let data: Data = try Data(contentsOf: URL(filePath: "Resources/arrivals-OXC.json"))
    let arrivals: StationArrivals = try resolveArrivals(data)
    print("ARRIVALS RESOLVED")
    return arrivals
}

@Test func StationMatch()throws {
    let oxc = try getStationArrivals()

    #expect(oxc.station == "OXC")
    #expect(oxc.arrivals.count == 7)
    #expect(oxc.arrivals[0].secondsToArrival == 172)
    #expect(oxc.arrivals[3].likelySecondsToArrival == nil)
    #expect(oxc.arrivals[4].destination == nil)
}