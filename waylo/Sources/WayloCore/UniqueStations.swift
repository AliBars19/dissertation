public func uniqueStations(_ network: TubeNetwork) -> [Station]{
    var list: [Station] = []
    
    for line: TubeLine in network.lines{
        list.append(contentsOf: line.stations)
    }
    
    let groups: [String : [Station]] = Dictionary(grouping: list, by: {$0.code})
    
    list.removeAll()//empty the old list, its the same type that were gna return so its reusable
    
    for group: [Station] in groups.values {
        var latTotal: Double = 0.0
        var lonTotal: Double = 0.0
        let count: Double = Double(group.count)
        for station: Station in group{
            latTotal = latTotal + station.lat//because one station has many lines according to each line they have a different station lat and lon so were js getting the avg
            lonTotal = lonTotal + station.lon
        }
        latTotal = latTotal / count
        lonTotal = lonTotal / count

        list.append(Station(code: group[0].code, name: group[0].name, lat: latTotal, lon: lonTotal))
    }

    return list.sorted(by: {$0.code < $1.code})
}

public func stationNames(_ stations: [Station]) -> [String : String] {
    var namesdict: [String : String] = [:]

    for station: Station in stations {
        namesdict[station.code] = station.name
    }

    return namesdict
}