import struct
from datetime import datetime
import numpy as np

class Goo:
    def __init__(self, data, size, file, params, exposure, xOffset, yOffset) -> None:
        self.data = data
        self.file = file
        self.params = params
        self.size = size
        self.exposure = exposure
        self.xOffset = xOffset
        self.yOffset = yOffset

        self.create()

    def getVersion(self):
        return 'V3.0'.encode('ascii')
    
    def getMagic(self):
        return b"\x07\x00\x00\x00\x44\x4c\x50\x00"
    
    def getSoftware(self):
        return ('Gerber2Goo converter'.ljust(32) + '1.0.0'.ljust(24)).encode('ascii')
    
    def getTime(self):
        now = datetime.now()
        return now.strftime("%Y-%m-%d %H:%M:%S").ljust(24).encode('ascii')
    
    def writeHeader(self, f):
        f.write(self.getVersion())
        f.write(self.getMagic())
        f.write(self.getSoftware())
        f.write(self.getTime())
        f.write(self.params['printerName'].ljust(32).encode('ascii'))
        f.write(self.params['printerType'].ljust(32).encode('ascii'))
        f.write(self.params['resinProfile'].ljust(32).encode('ascii'))
        f.write(b'\x00\x00') #Anti-aliasing level
        f.write(b'\x00\x00') #Grey level
        f.write(b'\x00\x00') #Blur level
        f.write(b'\x00' * (2*116*116))
        f.write(b'\x0d\x0a') #Delimiter
        f.write(b'\x00' * (2*290*290))
        f.write(b'\x0d\x0a') #Delimiter
        f.write(int(1).to_bytes(4)) #Layers
        f.write(int(self.params['width']).to_bytes(2))
        f.write(int(self.params['height']).to_bytes(2))
        f.write(b'\x00') # X mirror
        f.write(b'\x01') # Y mirror
        f.write(struct.pack('>f', self.params['xSize'])) # X size
        f.write(struct.pack('>f', self.params['ySize'])) # Y size
        f.write(struct.pack('>f', self.params['zSize'])) # Z size
        f.write(struct.pack('>f', self.params['layerThickness']))
        f.write(struct.pack('>f', self.exposure))
        f.write(b'\x01') #Exposure dely mode
        f.write(struct.pack('>f', self.params['turnOffTime']))
        f.write(struct.pack('>f', self.params['bottomBeforeLiftTime']))
        f.write(struct.pack('>f', self.params['bottomAfterLiftTime']))
        f.write(struct.pack('>f', self.params['bottomAfterRetractTime']))
        f.write(struct.pack('>f', self.params['bottomLiftTime']))
        f.write(struct.pack('>f', self.params['afterLiftTime']))
        f.write(struct.pack('>f', self.params['afterRetractTime']))
        f.write(struct.pack('>f', self.exposure))

        f.write(int(self.params['bottomLiftLayers']).to_bytes(4))

        f.write(struct.pack('>f', self.params['bottomLiftDistance']))
        f.write(struct.pack('>f', self.params['bottomLiftSpeed']))
        f.write(struct.pack('>f', self.params['liftDistance']))
        f.write(struct.pack('>f', self.params['liftSpeed']))
        f.write(struct.pack('>f', self.params['bottomRetractDistance']))
        f.write(struct.pack('>f', self.params['bottomRetractSpeed']))
        f.write(struct.pack('>f', self.params['retractDistance']))
        f.write(struct.pack('>f', self.params['retractSpeed']))
        f.write(struct.pack('>f', self.params['bottomSecondLiftDistance']))
        f.write(struct.pack('>f', self.params['bottomSecondLiftSpeed']))
        f.write(struct.pack('>f', self.params['secondLiftDistance']))
        f.write(struct.pack('>f', self.params['secondLiftSpeed']))
        f.write(struct.pack('>f', self.params['bottomSecondRetractDistance']))
        f.write(struct.pack('>f', self.params['bottomSecondRetractSpeed']))
        f.write(struct.pack('>f', self.params['secondRetractDistance']))
        f.write(struct.pack('>f', self.params['secondRetractSpeed']))

        f.write(int(255).to_bytes(2))
        f.write(int(255).to_bytes(2))
        f.write(int(self.params['advanceMode']).to_bytes(1))
        f.write(int(0).to_bytes(4)) #Printing time
        f.write(struct.pack('>f', 0)) #Total volume
        f.write(struct.pack('>f', 0)) #Total weight
        f.write(struct.pack('>f', 0)) #Total price
        f.write('$'.ljust(8).encode('ascii')) #Price unit
        f.write(b'\x00\x02\xfb\x95') #Offset of LayerContent
        f.write(b'\x01') #Gray scale level
        f.write(int(8).to_bytes(2)) #Transition layers

    def writeLayerHeader(self, f):
        f.write(b'\x00\x00') #Pause flag
        f.write(struct.pack('>f', 3)) #Pause position Z
        f.write(struct.pack('>f', 0.05)) #layer position Z
        f.write(struct.pack('>f', self.exposure)) #layer exposure time
        f.write(struct.pack('>f', 0)) #layer off time
        f.write(struct.pack('>f', 0)) #Before lift time
        f.write(struct.pack('>f', 0)) #After lift time
        f.write(struct.pack('>f', 1)) #After retract time
        f.write(struct.pack('>f', 3)) #Lift distance
        f.write(struct.pack('>f', 600)) #Lift speed
        f.write(struct.pack('>f', 4)) #Second lift distance
        f.write(struct.pack('>f', 320)) #Second lift speed
        f.write(struct.pack('>f', 5.5)) #Retract distance
        f.write(struct.pack('>f', 320)) #Retract speed
        f.write(struct.pack('>f', 1.5)) #Second retract distance
        f.write(struct.pack('>f', 90)) #Second retract speed

        f.write(int(255).to_bytes(2)) #Light PWM

    def writeEnd(self, f):
        f.write(b'\x00\x00\x00\x07\x00\x00\x00\x44\x4c\x50\x00')

    def create(self):
        f = open(self.file, mode="wb")

        self.writeHeader(f)
        self.addLayer(f)
        self.writeEnd(f)

        f.close()

    def addLayer(self, f):
        image = self.getImageData()

        self.writeLayerHeader(f)
        f.write(b'\x0d\x0a') #Delimiter
        f.write(int(len(image)).to_bytes(4)) #Data size
        f.write(image)
        f.write(b'\x0d\x0a') #Delimiter

    def getColor(self, rgb):
        color = int(sum(rgb) / len(rgb))
        if (color == 0):
            return 0
        else:
            return 255

    def createImage(self):
        pixels = np.full((self.params['height'], self.params['width']), 0)
        width, height = self.size
        for i in range(width):
            for j in range(height):
                pixels[j+self.yOffset][i+self.xOffset] = self.getColor(self.data[i, j])

        # plt.imshow(pixels, cmap='gray')
        # plt.axis('off')
        # plt.show()
        # exit(0)
        
        image = b''
        length = 0
        pixel = self.getColor(self.data[0, 0])
        for row in pixels:
            for item in row:
                if item == pixel:
                    length += 1
                else:
                    image += self.getChunk(pixel, length)
                    length = 1
                    pixel = item
        image += self.getChunk(pixel, length)
        
        # f = open('lay2.hex', mode="wb")
        # f.write(image)
        # f.close()

        return image
    
    def getChunk(self, pixel, length):
        if pixel == 0:
            color = 0b00
        else:
            color = 0b11

        low = length & 0x0F
        data = b''
        
        if length == 0:
            return b''
        elif length < 16:
            lengthType = 0b00
        elif length < 4096: # 2^12
            lengthType = 0b01
            data += (length >> 4 & 0xFF).to_bytes()
        elif length < 1048576: # 2^20
            lengthType = 0b10
            data += (length >> 12 & 0xFF).to_bytes() + (length >> 4 & 0xFF).to_bytes()
        elif length < 268435456: # 2^28
            lengthType = 0b11
            data += (length >> 20 & 0xFF).to_bytes() + (length >> 12 & 0xFF).to_bytes() + (length >> 4 & 0xFF).to_bytes()
        else:
            raise Exception('large number')
        
        first = color << 6 | lengthType << 4 | low

        return first.to_bytes() + data
        

    def getImageData(self):
        data = self.createImage()
        
        return b'\x55' + data + self.getChecksum(data)

    def getChecksum(self, data):
        sum = 0
        for byte in data:
            sum += byte
        
        return (255 - (sum & 0xFF)).to_bytes()