import SwiftUI
import WayloCore

func convertTrackPoints(_ tunnel: Tunnels) -> [CLLocationCoordinate2D] {//in networks.json our data points are stored as {valA,valB} but obvs swift wants it as CLLocationCoord2d so this is that converting process. coordinate0 is the lat and coordinate1 is the lon
    var coords: [CLLocationCoordinate2D] = []

    for coordinate: [Double] in tunnel.points {
        coords.append(CLLocationCoordinate2D(latitude: coordinate[0], longitude: coordinate[1]))
    }

    return coords
}

func convertLine(_ line: TubeLine) -> [[CLLocationCoordinate2D]] {//converts a single set of track points into a list of lists for track pooints of the ENTIRE line. about to draw it :)
    var tunnels: [[CLLocationCoordinate2D]] = []

    for tunnel: Tunnels in line.tunnels {
        tunnels.append(convertTrackPoints(tunnel))
    }

    return tunnels
}

func convertNetwork(_ network: TubeNetwork) -> [DrawnLine] {
    var lines: [DrawnLine] = []

    for line: TubeLine in network.lines {
        lines.append(DrawnLine(id: line.line, colour: lineColour(line.line), tracks: convertLine(line)))
    }

    return lines
}