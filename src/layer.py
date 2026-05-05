import matplotlib.pyplot as plt
import numpy as np
import crcmod
import hashlib

class Layer:
    def __init__(self, file, width, height) -> None:
        self.file = file
        self.width = width
        self.height = height

    def read(self):
        f = open(self.file, mode="rb")
        data = f.read()

        magic = data[0]
        checksum = data[-1:]
        data = data[1:-1]

        


        result = self.decode_chunks(data)
        length = len(result)
        side_length = int(np.sqrt(length))

        image = np.array(result).reshape(side_length, -1)
        plt.imshow(image, cmap='gray')
        plt.axis('off')
        plt.show()
        


    def decode_chunks(self, byte_sequence):
        decoded_data = []
        idx = 0
        size = 0
        
        while idx < len(byte_sequence):
            byte = byte_sequence[idx]
            r_byte = byte & 0b1111
            chunk_type = (byte >> 6) & 0b11
            chunk_length_type = (byte >> 4) & 0b11


            if chunk_type == 0b00:
                color = 0x0
            elif chunk_type == 0b01:
                idx += 1
                color = byte_sequence[idx]
            elif chunk_type == 0b10:
                print('diff')
                return
            elif chunk_type == 0b11:
                color = 0xff


            if (chunk_type != 0b10):
                if chunk_length_type == 0b00:
                    length = r_byte
                    idx += 1
                elif chunk_length_type == 0b01:
                    length = (byte_sequence[idx + 1] << 4) | r_byte
                    idx += 2
                elif chunk_length_type == 0b10:
                    length = (byte_sequence[idx + 1] << 12) | (byte_sequence[idx + 2] << 4) | r_byte
                    idx += 3
                elif chunk_length_type == 0b11:
                    length = (byte_sequence[idx + 1] << 20) | (byte_sequence[idx + 2] << 12) | (byte_sequence[idx + 3] << 4) | r_byte
                    idx += 4

            decoded_data += [color] * length

        return decoded_data