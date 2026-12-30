import SwiftUI

func lineColour (_ number: Int) -> Color {
    switch number {
        case 1: return Color(red: 178/255, green: 99/255, blue: 0/255)
        case 2: return Color(red: 220/255, green: 36/255, blue: 31/255)
        case 3: return Color(red: 255/255, green: 200/255, blue: 10/255)
        case 4: return Color(red: 0/255, green: 125/255, blue: 50/255)
        case 5: return Color(red: 245/255, green: 137/255, blue: 166/255)
        case 6: return Color(red: 131/255, green: 141/255, blue: 147/255)
        case 7: return Color(red: 155/255, green: 0/255, blue: 88/255)
        case 8: return Color.black
        case 9: return Color(red: 0/255, green: 25/255, blue: 168/255)
        case 10: return Color(red: 3/255, green: 155/255, blue: 229/255)
        case 11: return Color(red: 118/255, green: 208/255, blue: 189/255)
        default: return Color.white
    }
}

func lineTextColour(_ number: Int) -> Color {
    switch number {
        case 3: return Color.black
        case 5: return Color.black
        case 11: return Color.black
        default: return Color.white
    }
}