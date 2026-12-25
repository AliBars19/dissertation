import Observation
import WayloCore
import SwiftUI

@Observable
class ZoomState{
    var level: Int = 5
}

struct StationDot: View { 
    let zoom: ZoomState
    var body: some View{
        Circle()
            .fill(.white)
            .stroke(.black,lineWidth: dotSize(zoom.level)/3)
            .frame(width: dotSize(zoom.level)*2, height: dotSize(zoom.level)*2)
            .frame(width: tapSize(zoom.level), height: tapSize(zoom.level))
            .contentShape(Rectangle())
    }
}