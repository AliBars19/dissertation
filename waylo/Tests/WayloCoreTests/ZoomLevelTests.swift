import Testing
import Foundation
import WayloCore

@Test func InfTest(){
    #expect(zoomLevel(Double.nan) == 10)
    #expect(zoomLevel(Double.infinity) == 10)
}

@Test func level5Test() {
    #expect(zoomLevel(2000) == 1)
    #expect(zoomLevel(3201) == 2)
    #expect(zoomLevel(19_999.99999999) == 5)
}