# Intentionally BAD: demonstrates that deleting in a later layer does not shrink the image.
FROM alpine:3.20

RUN dd if=/dev/urandom of=/big.bin bs=1M count=50
# This "removes" the file, but layer 1 still contains it -> image stays ~50 MB larger.
RUN rm /big.bin

# The correct way (single layer, nothing left behind):
# RUN dd if=/dev/urandom of=/big.bin bs=1M count=50 && do_something /big.bin && rm /big.bin

CMD ["sh", "-c", "ls -la / && echo 'big.bin is gone... or is it? run: docker history <image>'"]
