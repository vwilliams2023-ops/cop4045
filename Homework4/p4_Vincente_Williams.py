import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import image_blur as ib

def img_miniature(img: np.ndarray,blur1,blur2,blur3):
    topblur = ib.img_blur(img, np.ones((blur1,blur1)))
    midblur = ib.img_blur(img, np.ones((blur2,blur2)))
    botblur = ib.img_blur(img, np.ones((blur3,blur3)))
    blurthird=img.shape[0]//3
    top= topblur[0:blurthird] 
    middle=midblur[blurthird:2*blurthird]
    bottom=botblur[2*blurthird:]
    return np.vstack([top,middle,bottom])


def main():
    img=ib.image_load("florida-keys-800-480.jpg")
    blurredimg=img_miniature(img,10,1,10)
    ib.image_save("blurry_florida-keys-800-480.jpg",blurredimg)

if __name__ == "__main__":
    main()
    