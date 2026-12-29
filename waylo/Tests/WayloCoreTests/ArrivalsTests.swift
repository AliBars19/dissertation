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
    let oxc: StationArrivals = try getStationArrivals()

    #expect(oxc.station == "OXC")
    #expect(oxc.arrivals.count == 7)
    #expect(oxc.arrivals[0].secondsToArrival == 172)
    #expect(oxc.arrivals[3].likelySecondsToArrival == nil)
    #expect(oxc.arrivals[4].destination == nil)
}

@Test func textMatch() async throws {

    #expect(arrivalText(0) == "Due")
    #expect(arrivalText(29) == "Due")
    #expect(arrivalText(30) == "1 min")
    #expect(arrivalText(89) == "1 min")
    #expect(arrivalText(90) == "2 min")
}

@Test func platformMatch() async throws {
    #expect(platformDirection("Southbound - Platform 5") == "Southbound")
    #expect(platformDirection("Westbound - Platform 26") == "Westbound")
    #expect(platformDirection("Inner Rail - Platform 3") == "Inner Rail")
    #expect(platformDirection("Platform 2/3") == "Platform 2/3")
    #expect(platformDirection("") == "Not Available")
}

@Test func cardsTest() async throws {
    let oxc: StationArrivals = try getStationArrivals()
    let data: Data = try Data(contentsOf: URL(filePath: "Resources/platforms.json"))
    let platforms: [Int: String] = try resolvePlatforms(data)

    let result: [LineCard] = lineCards(oxc.arrivals, platforms)

    #expect(result.count == 3)
    #expect(result[0].line == 1)
    #expect(result[1].directions[1].direction == "Westbound")
    #expect(result[1].directions[1].trains[1].secondsToArrival == 610)
}