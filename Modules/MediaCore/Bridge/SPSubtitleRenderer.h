#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <stdint.h>

@interface SPSubtitleRenderer : NSObject

- (instancetype)initWithDevice:(id<MTLDevice>)device logId:(unsigned)logId;

@property (nonatomic) unsigned spLogId;

- (void)processChunk:(const uint8_t *)data length:(size_t)len ptsUs:(int64_t)ptsUs durationUs:(int64_t)durationUs;

- (void)setCodecPrivate:(NSData *)priv;

- (void)loadSubtitleText:(NSString *)text completion:(void (^)(BOOL ok))completion;

- (void)invalidatePendingLoads;

- (id<MTLTexture>)textureForTime:(int64_t)us viewportWidth:(int)vw viewportHeight:(int)vh;

- (void)forceNextSample;

- (void)resetTrack;

- (void)setFontScale:(double)scale;
- (void)setFontFamily:(NSString *)family;
- (void)setFontPointSize:(double)pointSize;

@property (nonatomic, readonly) BOOL hasSubtitles;

@property (nonatomic, readonly) CGPoint textureOrigin;

@property (atomic, copy) void (^publishCallback)(void);

@end

FOUNDATION_EXPORT NSString *SPSubtitleInlineTagsToASS(NSString *line);

// One already-decoded palette bitmap. `palette` holds 256 BGRA entries.
typedef struct {
    int x;
    int y;
    int width;
    int height;
    int linesize;
    const uint8_t *indices;
    const uint8_t *palette;
} SPBitmapSubtitleRect;

@interface SPBitmapSubtitleRenderer : NSObject
- (instancetype)initWithDevice:(id<MTLDevice>)device;
- (void)setFrameWithRects:(const SPBitmapSubtitleRect *)rects
                    count:(NSInteger)count
               frameWidth:(int)frameWidth
              frameHeight:(int)frameHeight
                    ptsUs:(int64_t)ptsUs
                durationUs:(int64_t)durationUs;
- (id<MTLTexture>)textureForTime:(int64_t)us;
- (void)setScale:(double)scale;
- (void)reset;
@property (nonatomic, readonly) BOOL hasSubtitles;
@end
