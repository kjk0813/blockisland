import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=await b.new_page(viewport={'width':900,'height':640})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
    await pg.goto('file://test.html');await pg.wait_for_timeout(1500)
    await pg.click('#startNew');await pg.wait_for_timeout(1500)
    await pg.click('text=できた');await pg.wait_for_timeout(500)
    r=await pg.evaluate("""__ev(String.raw`(()=>{S.level=4;enterHome();buildHome();return [scene,FLOOR,!!home2,!!home3]})()`)""")
    print('enter',r);await pg.wait_for_timeout(800)
    for n in [2,3]:
      print(await pg.evaluate(f"__ev(String.raw`(()=>{{goFloor({n});return [FLOOR,homePos.x,homePos.z,canWalkHome?canWalkHome(homePos.x,homePos.z):'?']}})()`)"))
      await pg.wait_for_timeout(900);await pg.screenshot(path=f'f{n}.png')
    # walk the 3F around, open quizzes
    for k in ['f3clock','f3color','f3shape']:
      await pg.evaluate(f"__ev(String.raw`(()=>f3Action('{k}'))()`)");await pg.wait_for_timeout(700);await pg.screenshot(path=f'q_{k}.png')
      await pg.evaluate("__ev(String.raw`(()=>{const c=document.querySelector('#qCh button');c&&c.click()})()`)");await pg.wait_for_timeout(300)
      await pg.evaluate("__ev(String.raw`(()=>{typeof qClose==='function'&&qClose();const q=document.querySelector('#quiz');})()`)")
      await pg.keyboard.press('Escape');await pg.wait_for_timeout(300)
    await pg.screenshot(path='after.png')
    await pg.evaluate("__ev(String.raw`(()=>{document.querySelectorAll('#qCh button').length})()`)")
    await pg.evaluate("__ev(String.raw`(()=>f3Action('f3hammock'))()`)");await pg.wait_for_timeout(1200);await pg.screenshot(path='ham.png')
    await pg.evaluate("__ev(String.raw`(()=>{typeof standUp==='function'&&standUp()})()`)")
    print(await pg.evaluate("__ev(String.raw`(()=>{goFloor(2);const a=[FLOOR,homePos.x,homePos.z];goFloor(1);return a.concat([FLOOR,homePos.x,homePos.z,iblk===iblk1])})()`)"))
    print(await pg.evaluate("__ev(String.raw`(()=>{goFloor(2);goFloor(3);resetFloor();return [FLOOR,iblk===iblk1]})()`)"))
    await pg.evaluate("__ev(String.raw`(()=>{goFloor(2);homePos.x=11.6;homePos.z=5.2;camS.tYaw=Math.PI*.75;snapCam()})()`)");await pg.wait_for_timeout(900);await pg.screenshot(path='f2stairs.png')
    print('errs',errs[:5])
    await b.close()
asyncio.run(main())
