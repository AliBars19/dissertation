let runTimes: [String: Int] = ["OXC": 90, "GPK": 120]

func withIfLet(_ station: String) -> String {
    if let seconds: Int = runTimes[station]{
        return "\(station): \(Double(seconds)/60) minutes"
    }
    else {
        return "\(station): unknown station"
    }
}

print(withIfLet("OXC"))
print(withIfLet("APK"))

func withGuard(_ station: String) -> String {
    guard let seconds: Int = runTimes[station] else{
        return "\(station): unknown station gang"
    }
    return "\(seconds): minutes LOL"
}

print(withGuard("OXC"))
print(withGuard("APK"))