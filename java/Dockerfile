FROM ubuntu:20.04

RUN apt-get update && apt-get install -y iproute2 curl && rm -rf /var/lib/apt/lists/*

RUN curl -L -o /tmp/zulu7.tar.gz \
    "https://cdn.azul.com/zulu/bin/zulu7.56.0.11-ca-jdk7.0.352-linux_x64.tar.gz" \
    && tar -xzf /tmp/zulu7.tar.gz -C /opt/ \
    && mv /opt/zulu7.56.0.11-ca-jdk7.0.352-linux_x64 /opt/jdk \
    && rm /tmp/zulu7.tar.gz

ENV JAVA_HOME=/opt/jdk
ENV PATH="$JAVA_HOME/bin:$PATH"

RUN java -version