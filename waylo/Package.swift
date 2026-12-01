// swift-tools-version: 6.0

import PackageDescription

let package = Package(
    name: "waylo",
    platforms: [
        .iOS(.v17),
        .macOS(.v14),
    ],
    products: [
        // An xtool project should contain exactly one library product,
        // representing the main app.
        .library(
            name: "waylo",
            targets: ["waylo"]
        ),
    ],
    targets: [
        .target(
            name: "waylo",
            dependencies: ["WayloCore"]
        ),
        .target(
            name: "WayloCore",
        ),
        .testTarget (
            name: "WayloCoreTests",
            dependencies: ["WayloCore"]
        )
    ]
)
