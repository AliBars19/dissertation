import Foundation

public func zoomLevel(_ distance: Double) -> Int{
    switch distance {
        case ...3_200:
            return 1
        case ...5_000:
            return 2
        case ...8_000:
            return 3
        case ...12_600:
            return 4
        case ...20_000:
            return 5
        case ...32_000:
            return 6
        case ...50_000:
            return 7
        case ...80_000:
            return 8
        case ...126_000:
            return 9
        default:
            return 10
    }
}

public func dotSize(_ level: Int) -> Double {
    switch level{
        case 1:
            return 14
        case 2:
            return 12
        case 3:
            return 11
        case 4:
            return 10
        case 5:
            return 8
        case 6:
            return 7
        case 7:
            return 6
        case 8:
            return 5
        case 9:
            return 4
        default:
            return 3
    }
}

public func tapSize(_ level: Int) -> Double {
    switch level{
        case 1:
            return 44
        case 2:
            return 44
        case 3:
            return 44
        case 4:
            return 44
        case 5:
            return 44
        case 6:
            return 36
        case 7:
            return 28
        case 8:
            return 20
        case 9:
            return 14
        default:
            return 0 
    }
}