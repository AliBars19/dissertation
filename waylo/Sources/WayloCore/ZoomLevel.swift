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