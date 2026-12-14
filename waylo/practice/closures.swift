let times: [Int] = [90, 223, 120, 75, 105]

func isSlow(_ t: Int) -> Bool {
    return t > 100
}
//print(times.filter(isSlow))

print(times.filter {t in isSlow(t) })

var selected: Int = 0
func select(_ t: Int) { 
    selected = t
}

let tapOnLongest: () -> Void = {select(223)}
print(selected, " 1")
tapOnLongest()
print(selected," 2")