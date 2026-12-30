
public struct MapArea: Sendable {
    public let centreLat: Double
    public let centreLon: Double
    public let latSize: Double
    public let lonSize: Double
}

public func nearbyStops(_ code: String, _ line: TubeLine) -> Set<String> {

    var stops: Set<String> = [code]

    for _ in 1...3{ 
        var found: Set<String> = []

        for tunnel: Tunnels in line.tunnels{
            if(stops.contains(tunnel.fromStation)){
                found.insert(tunnel.toStation)
            }
        }
        stops.formUnion(found)
    }

    return stops
}

public func surroundingArea(_ codes: Set<String>, _ stations: [Station]) -> MapArea? {
    var latList: [Double] = []
    var lonList: [Double] = []

    for station: Station in stations{
        if codes.contains(station.code){
            latList.append(station.lat)
            lonList.append(station.lon)
        }
    }

    guard let smallLat: Double = latList.min() else {
        return nil
    }

    guard let bigLat: Double = latList.max() else {
        return nil
    }

    guard let smallLon: Double = lonList.min() else {
        return nil
    }

    guard let bigLon: Double = lonList.max() else {
        return nil
    }

    let centreLat = (bigLat + smallLat) / 2
    let centreLon = (bigLon + smallLon) / 2

    let latSize = bigLat - smallLat
    let lonSize = bigLon - smallLon

    return MapArea(centreLat: centreLat, centreLon: centreLon, latSize: latSize, lonSize: lonSize)
}