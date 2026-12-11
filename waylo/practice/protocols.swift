import Foundation

protocol Shape {
    var name: String {get}
    func area() -> Double
}

extension Shape {
    func describe() -> String  {"\(name) with area \(area())"}
}

struct Square: Shape {
    let side: Double
    let name: String = "square"
    func area() -> Double {
        return side * side
        
    }
}

struct Circle: Shape {
    let radius: Double
    let name: String = "circle"
    func area() -> Double {
        return Double.pi * radius * radius
    }
}

let start: Date = Date()
let shapes: [any Shape] = [Square(side: 2), Circle(radius: 1), Square(side: 3)]

var total: Double = 0.0

for shape: any Shape in shapes {
    let s: String = shape.describe()
    total = total + shape.area()
    print(s)
}

print("total", total)

//---------------


struct Ticket: Hashable, CustomStringConvertible {
    let from: String
    let to: String
    var description: String { "\(from) to \(to) " }
}

let a: Ticket = Ticket(from: "Brixton",to: "Victoria")
let b: Ticket = Ticket(from: "Brixton",to: "Victoria")

print(a == b)

let unique: Set<Ticket> = [a,b, Ticket(from: "Euston", to:"Oxford Circus")]

print(unique.count)
print(a)

print("tte: ", Date().timeIntervalSince(start))
