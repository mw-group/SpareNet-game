# Read back the unlit renders as sRGB bytes and collate without resampling.
def contact_sheet():
 w,h=796,448
 result=np.ones((6*h+28,1600,4),'f')
 result[:,:,:3]=(.061,.072,.083)
 for order,j in enumerate([3,1,0,2,5,4,7,6,9,8,10,11]):
  im=bpy.data.images.load(path('tmp/view%02i.png'%j),check_existing=False)
  im.colorspace_settings.name='Non-Color'
  assert tuple(im.size)==(w,h)
  rgb=np.empty((h,w,4),'f');im.pixels.foreach_get(rgb.ravel())
  l=2+(order%2)*(w+4);bot=4+(5-order//2)*(h+4)
  result[bot:bot+h,l:l+w,:]=rgb
  bpy.data.images.remove(im)
 img=bpy.data.images.new('Southern works',result.shape[1],result.shape[0],alpha=False)
 img.colorspace_settings.name='Non-Color'
 img.pixels.foreach_set(result.ravel())
 img.filepath_raw=path('out/sheet.png');img.file_format='PNG';img.save()
if not quick and not ('few' in args or 'norender' in args):contact_sheet()
