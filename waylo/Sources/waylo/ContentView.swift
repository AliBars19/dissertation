import SwiftUI
import MapKit
import WayloCore


struct ContentView: View {

    private let minZoom: Double = 2_000
    private let maxZoom: Double = 200_000

    private let startDistance: Double = 4_000

    private let londonCenter: CLLocationCoordinate2D = CLLocationCoordinate2D(latitude: 51.5073, longitude: -0.1276)//focusing the center on charing cross station basically the center of underground
    private let mapCenter: CLLocationCoordinate2D = CLLocationCoordinate2D(latitude: 51.5537, longitude: -0.1770)
    private let boundSize: MKCoordinateSpan = MKCoordinateSpan(latitudeDelta: 0.3038, longitudeDelta: 0.8691)

    private let startRegion: MKCoordinateRegion //the spawn point of the app basically

    private let tubeBounds: MapCameraBounds

    private let network: TubeNetwork? = loadTubeNetwork()

    init(){
        startRegion = MKCoordinateRegion(center: londonCenter, latitudinalMeters: startDistance, longitudinalMeters: startDistance)//spawn point is gna be 30km high and 30km wide basicaly showing the entire tube network
        tubeBounds = MapCameraBounds(
            centerCoordinateBounds: MKCoordinateRegion(
                center: mapCenter,
                span: boundSize
            ),
        minimumDistance: minZoom,
        maximumDistance: maxZoom
        
        )
    }

    var body: some View{
        Map(initialPosition: .region(startRegion), bounds: tubeBounds)
            .mapStyle(.standard(elevation: .flat, emphasis: .muted , pointsOfInterest: .excludingAll, showsTraffic: false))
            
            .overlay(alignment: .center){
                if let network, let victoria: TubeLine = findTubeLine(10, network){
                    VStack {
                        Text("\(victoria.stations.count) stations on the victoria line")
                        Text("\(victoria.stations[0].name) is the first station on the victoria line")    
                    }

                }
                else{
                    Text("error")
                }
            }
    }
}