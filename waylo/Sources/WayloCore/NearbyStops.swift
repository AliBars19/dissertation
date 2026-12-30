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