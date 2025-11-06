const missions = [
    {
        id: 1,
        title: "Mission 1: The First Test",
        coordinates: [28.5729, -80.6490], // Cape Canaveral
        satelliteImageUrl: "https://earthengine.googleapis.com/v1/projects/earthengine-legacy/thumbnails/sentinel-2-l2a-c0-v1:S2A_MSIL2A_20210313T155701_N0214_R025_T17RNJ_20210313T184136",
        quiz: [
            {
                question: "What is the primary texture at this location?",
                answers: {
                    a: "Smooth/Metallic",
                    b: "Rough/Natural",
                    c: "Liquid/Flowing"
                },
                correctAnswer: "a"
            },
            {
                question: "What is the dominant color?",
                answers: {
                    a: "Green",
                    b: "Blue",
                    c: "Grey"
                },
                correctAnswer: "c"
            },
            {
                question: "What is the general shape of the most prominent structure?",
                answers: {
                    a: "Circular",
                    b: "Rectangular",
                    c: "Towering/Vertical"
                },
                correctAnswer: "c"
            }
        ]
    }
];
