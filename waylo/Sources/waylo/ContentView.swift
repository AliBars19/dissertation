import SwiftUI
import MapKit
import WayloCore

struct DrawnLine: Identifiable {
    let id: Int
    let colour: Color
    let tracks: [[CLLocationCoordinate2D]]
}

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

    private let drawnLines: [DrawnLine]

    private let osmLink: URL = URL(string: "https://www.openstreetmap.org/copyright")!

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

        if let network: TubeNetwork{
            drawnLines = convertNetwork(network)
        }
        else{
            print("ALL LINES NOT init")
            drawnLines = []
        }
    }

    var body: some View{
        Map(initialPosition: .region(startRegion), bounds: tubeBounds, interactionModes: [.pan, .zoom]){
            ForEach(drawnLines){ line in
                ForEach(line.tracks.indices, id: \.self){ i in
                    MapPolyline(coordinates: line.tracks[i]).stroke(line.colour, lineWidth: 4)    
                }
            }
        }
            .mapControlVisibility(.hidden)
            .mapStyle(.standard(elevation: .flat, emphasis: .muted , pointsOfInterest: .excludingAll, showsTraffic: false))
            .overlay(alignment: .bottomLeading){
                Link("© OpenStreetMap", destination: osmLink)
                    .font(.system(size: 9))
                    .foregroundStyle(.gray)
                    .padding(.leading, 12)
                    .padding(.bottom, 30)
            }
            .overlay{
                if drawnLines.isEmpty{
                    VStack{
                        Text("No lines to display. if ur seeing this something SERIOUSLY went wrong")
                    }
                }
                
            }
    }
}

private func convertTrackPoints(_ tunnel: Tunnels) -> [CLLocationCoordinate2D] {//in networks.json our data points are stored as {valA,valB} but obvs swift wants it as CLLocationCoord2d so this is that converting process. coordinate0 is the lat and coordinate1 is the lon
    var coords: [CLLocationCoordinate2D] = []

    for coordinate: [Double] in tunnel.points {
        coords.append(CLLocationCoordinate2D(latitude: coordinate[0], longitude: coordinate[1]))
    }

    return coords
}

private func convertLine(_ line: TubeLine) -> [[CLLocationCoordinate2D]] {//converts a single set of track points into a list of lists for track pooints of the ENTIRE line. about to draw it :)
    var tunnels: [[CLLocationCoordinate2D]] = []

    for tunnel: Tunnels in line.tunnels {
        tunnels.append(convertTrackPoints(tunnel))
    }

    return tunnels
}

private func convertNetwork(_ network: TubeNetwork) -> [DrawnLine] {
    var lines: [DrawnLine] = []

    for line: TubeLine in network.lines {
        lines.append(DrawnLine(id: line.line, colour: lineColour(line.line), tracks: convertLine(line)))
    }

    return lines
}