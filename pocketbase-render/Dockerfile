FROM alpine:3.20
RUN apk add --no-cache ca-certificates unzip wget
ARG PB_VERSION=0.40.6
RUN wget -O /tmp/pb.zip https://github.com/pocketbase/pocketbase/releases/download/v${PB_VERSION}/pocketbase_${PB_VERSION}_linux_amd64.zip \
    && unzip /tmp/pb.zip -d /pb \
    && chmod +x /pb/pocketbase \
    && rm /tmp/pb.zip
WORKDIR /pb
ENV PORT=10000
EXPOSE 10000
CMD sh -c "/pb/pocketbase serve --http=0.0.0.0:${PORT} --dir=/data/pb_data"
