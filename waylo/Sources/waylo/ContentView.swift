import SwiftUI
import MapKit

struct ContentView: View {
    
    private let london: CLLocationCoordinate2D = CLLocationCoordinate2D(latitude: 51.5073, longitude: -0.1276)//focusing the center on charing cross station basically the center of underground

    private let startRegion: MKCoordinateRegion //the spawn point of the app basically

    init(){
        startRegion = MKCoordinateRegion(center: london, latitudinalMeters: 30_000, longitudinalMeters: 30_000)//spawn point is gna be 30km high and 30km wide basicaly showing the entire tube network
    }

    var body: some View{
        Map(initialPosition: .region(startRegion))
            .mapStyle(.standard(elevation: .flat, emphasis: .muted , pointsOfInterest: .excludingAll, showsTraffic: false))
    }
}