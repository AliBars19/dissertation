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
    private let sheetHeight: Double = 420

    private let londonCenter: CLLocationCoordinate2D = CLLocationCoordinate2D(latitude: 51.5073, longitude: -0.1276)//focusing the center on charing cross station basically the center of underground
    private let mapCenter: CLLocationCoordinate2D = CLLocationCoordinate2D(latitude: 51.5537, longitude: -0.1770)
    private let boundSize: MKCoordinateSpan = MKCoordinateSpan(latitudeDelta: 0.3038, longitudeDelta: 0.8691)

    private let startRegion: MKCoordinateRegion //the spawn point of the app basically

    private let tubeBounds: MapCameraBounds

    private let network: TubeNetwork? = loadTubeNetwork()

    private let drawnLines: [DrawnLine]

    private let stationsList: [Station] 

    private let names: [String : String]

    @State private var selectedStation: Station?
    @State private var selectedDirection: SelectedDirection?
    @State private var zoom: ZoomState = ZoomState()
    @State private var camera: MapCameraPosition

    private let osmLink: URL = URL(string: "https://www.openstreetmap.org/copyright")!

    init(){
        
        startRegion = MKCoordinateRegion(center: londonCenter, latitudinalMeters: startDistance, longitudinalMeters: startDistance)//spawn point is gna be 30km high and 30km wide basicaly showing the entire tube network
        self._camera = State(initialValue: .region(startRegion))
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
            stationsList = uniqueStations(network)
            names = stationNames(stationsList)
        }
        else{
            print("ALL LINES NOT init therefore neither are station dots")
            drawnLines = []
            stationsList = []
            names = [:]
        }
    }

    private func moveToStation(){

        guard let station = selectedStation else{
            return
        }

        let center: CLLocationCoordinate2D = CLLocationCoordinate2D(latitude: station.lat, longitude: station.lon)

        withAnimation{
            camera = .region(MKCoordinateRegion(center: center, latitudinalMeters: 1_000, longitudinalMeters: 1_000))
        }
    }

    private func moveMap(){
        guard let station = selectedStation else {
            return 
        }
        guard let direction = selectedDirection else {
            moveToStation()
            return
        }
        guard let net = network else {
            return 
        }
        guard let line = findTubeLine(direction.line, net) else {
            return
        }
        guard let area = surroundingArea(nearbyStops(station.code, line), line.stations) else {
            return 
        }

        let center: CLLocationCoordinate2D = CLLocationCoordinate2D(latitude: area.centreLat, longitude: area.centreLon)

        let span: MKCoordinateSpan = MKCoordinateSpan(latitudeDelta: area.latSize * 1.3, longitudeDelta: area.lonSize * 1.3)
        
        withAnimation{
            camera = .region(MKCoordinateRegion(center: center, span: span))
        }
    }

    private func lineOpacity(_ number: Int) -> Double {
        guard let direction = selectedDirection else {
            return 1
        }

        if direction.line == number {
            return 1
        }

        return 0.1
    }

    var body: some View{
        Map(position: $camera, bounds: tubeBounds, interactionModes: [.pan, .zoom]){
            ForEach(drawnLines){ line in
                ForEach(line.tracks.indices, id: \.self){ i in
                    MapPolyline(coordinates: line.tracks[i]).stroke(line.colour.opacity(lineOpacity(line.id)), lineWidth: 4)    
                }
            }
            ForEach(stationsList.indices, id: \.self){ i in
                
                let coords: CLLocationCoordinate2D = CLLocationCoordinate2D(latitude: stationsList[i].lat, longitude: stationsList[i].lon)
                
                Annotation(stationsList[i].name, coordinate: coords){
                    StationDot(zoom: zoom)
                        .onTapGesture {
                            selectedStation = stationsList[i]
                        }
                }
                .annotationTitles(nameVisibility(stationsList[i].code))
            }
        }
        .safeAreaPadding(.bottom, selectedStation == nil ? 0 : sheetHeight)
            .onMapCameraChange(frequency: .continuous){ context in 
                let cam: Int = zoomLevel(context.camera.distance)
                if cam != zoom.level {
                    zoom.level = cam
                }
            }
            .sheet(item: $selectedStation){ station in 
                StationSheet(station: station, names: names, selectedDirection: $selectedDirection)//used a dollar here, like a pointer in cpp 
                    .presentationDetents([.height(sheetHeight), .large])
                    .presentationBackgroundInteraction(.enabled(upThrough: .height(sheetHeight)))
            }
            .onChange(of: selectedStation?.code){//prolly most important state chagne of all time
                selectedDirection = nil
                moveToStation()
            }
            .onChange(of: selectedDirection){
                moveMap()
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
            .overlay(alignment: .top){
                if drawnLines.isEmpty{
                    VStack{
                        Text("No lines to display. if ur seeing this something SERIOUSLY went wrong")
                    }
                }

                
            }
    }
}