"""Postflight from the release GLB. Run with plain Python after the Blender job."""
from plate import prepare, File, SOURCE, DEST, reviews, compose
from verify import test

if __name__ == '__main__':
    asset=prepare(File(DEST))
    test(asset, File(SOURCE))
    reviews(asset)
    compose(asset)
