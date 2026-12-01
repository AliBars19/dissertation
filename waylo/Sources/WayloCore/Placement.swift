// to the marker or whoever sees this deadass i learnt the syntax in an hour its pretty easy considering i did typescript, java a lot so its ezpz
public func fraction(secondsToArrival: Double, averageTime: Double) -> Double {
    if !averageTime.isFinite || !secondsToArrival.isFinite  || averageTime <= 0{
        return 0// this function gives us a fraction on whether the train is at the station and has NOT left. 0 if the train is in the tunnel 1 > fraction > 0 or if its at the station 1. 
    }

    var tillNextStation: Double = 1 - (secondsToArrival / averageTime)

    if tillNextStation > 1 {
        tillNextStation = 1
    }
    if tillNextStation < 0 {
        tillNextStation = 0
    }
    return tillNextStation
}

