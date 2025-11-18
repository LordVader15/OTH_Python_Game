UTF8 = {
    "horizontal_line": "\u2501",
    "vertical_line": "\u2503",
    "top_left_corner": "\u250F",
    "top_right_corner": "\u2513",
    "bottom_left_corner": "\u2517",
    "bottom_right_corner": "\u251B",
    "top_vertical": "\u2579",
    "bottom_vertical": "\u257B",
    "left_horizontal": "\u2578",
    "right_horizontal": "\u257A",
    
}



class Structure:
    def __init__(self, height, width):
        super().__init__()
        self._structure = []

    def print_structure(self):
        print("Home:")
        for row in self._structure:
            print("".join(row))   


class Home(Structure):
    def __init__(self, height=10, width=30):
        self.height = height
        self.width = width
        self._structure = self._fill_home(height, width)

    

    def _fill_home(self, height, width):
        structure = []
        for i in range(height):
            row = []
            for j in range(width):
                if i == 0 or i == height - 1:
                    row.append(UTF8["horizontal_line"])
                elif j == 0 or j == width - 1:
                    row.append(UTF8["vertical_line"])
                else:
                    row.append(" ")
            structure.append(row)
        structure[0][0] = UTF8["top_left_corner"]
        structure[0][width - 1] = UTF8["top_right_corner"]
        structure[height - 1][0] = UTF8["bottom_left_corner"]  
        structure[height - 1][width - 1] = UTF8["bottom_right_corner"]
        structure[height // 2][width - 1] = UTF8["top_vertical"]
        structure[height // 2].append(" City")
        structure[height // 2 + 1][width - 1] = UTF8["bottom_vertical"]
        structure[height - 1][2] = UTF8["left_horizontal"]
        structure[height - 1][3] = UTF8["right_horizontal"]
        structure.append(["" for _ in range(width)])
        structure[-1][2] = "Basement Entrance"
        
        

        return structure
    
    
        