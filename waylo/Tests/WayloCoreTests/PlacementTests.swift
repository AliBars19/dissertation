import Testing
import WayloCore

@Test func twoThirdsAlong(){
    let result: Double = fraction(secondsToArrival: 30, averageTime: 90)
    #expect(abs(result - 0.667) < 0.001)//expect is basically true or false like the condidition
}

@Test func atLastStation() {
    let result: Double = fraction(secondsToArrival: 90, averageTime: 90)  
    #expect(result == 0)
}

@Test func atNextStation(){
    let result: Double = fraction(secondsToArrival: 0, averageTime: 90)
    #expect(result == 1)
}

@Test func slowerThanUsual(){
    let result: Double = fraction(secondsToArrival: 120, averageTime: 90)
    #expect(result == 0)
}

@Test func lateTrain(){
    let result: Double = fraction(secondsToArrival: -10, averageTime: 90)
    #expect(result == 1)
}

@Test func corruptedData(){
    let result: Double = fraction(secondsToArrival: 30, averageTime: 0)
    #expect(result == 0)
}

@Test func NAN(){
    let result: Double = fraction(secondsToArrival: Double.nan, averageTime: -Double.nan)//I tested thjis with greatestfinitemagnitue and infinity but it failed on NAN so i improved the functiuon again
    #expect(result == 0)
}