import Foundation
let date: Date = Date()

struct Counter {
    var count: Int = 0
    mutating func inc() {
        count += 1
    }
}

var a: Counter = Counter()
var b: Counter = a//eez concept
b.inc()

print("Struct", a.count, b.count)

class sharedCounter {
    var count: Int
    init(count: Int) {
        self.count = count
    }
}

let c: sharedCounter = sharedCounter(count: 0)
let d: sharedCounter = c
d.count += 1

print("class:", c.count, d.count)
print(c === d)//== means same value === means same object type OHHHHHHHH. triple can only be used for class objects tho not for structs

var list1: [Int] = [1,2]
var list2: [Int] = list1
list2.append(3)
print("array:", list1.count, list2.count)

func bumpCopy(counter: Counter) -> Counter {
    var copy: Counter = counter
    copy.inc()
    return copy
}

func bumpShared(_ counter: sharedCounter) {
    counter.count += 1
}

var e: Counter = Counter()
let f: Counter = bumpCopy(counter: e)
print("function struct:", e.count, f.count)
bumpShared(c)
print("function class:", c.count, d.count)

e.inc()




print("tte", Date().timeIntervalSince(date))

