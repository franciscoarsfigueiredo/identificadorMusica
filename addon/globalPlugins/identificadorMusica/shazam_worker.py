import asyncio, json, sys
async def main():
    from shazamio import Shazam
    service=Shazam()
    result=await service.recognize(sys.argv[1])
    print(json.dumps(result,ensure_ascii=True))
if __name__=='__main__': asyncio.run(main())
