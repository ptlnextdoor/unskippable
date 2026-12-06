import os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw') + '/'
# name: (source, crop box in source px or None, display w, display h)
# All photos: NASA, public domain (images.nasa.gov). Raw files are downscaled to 3840 px wide.
ASSETS = {
    'launch': (R + 'launch.jpg', (0, 200, 3840, 2360), 1920, 1080),        # KSC-20250115-PH-FMX02_0001
    'night': (R + 'night_station.jpg', (0, 0, 3840, 2160), 1920, 1080),    # iss035e017673
    'spacewalk': (R + 'spacewalk.jpg', (0, 0, 3032, 1705), 1920, 1080),    # iss016e017501, label strip cropped
    'eva': (R + 'eva_truss.jpg', (0, 0, 3032, 1705), 1920, 1080),          # s116e06645, label strip cropped
    'truss': (R + 'truss.jpg', (900, 0, 3460, 2560), 960, 1080),           # iss061e003491
}
