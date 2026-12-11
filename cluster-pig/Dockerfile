FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    openjdk-8-jdk \
    openssh-server \
    openssh-client \
    iputils-ping \
    iproute2 \
    curl \
    wget \
    bzip2 \
    python3 \
    python3-pip \
    vim \
    net-tools \
    procps \
    sudo \
    ca-certificates \
    fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install --no-cache-dir pandas matplotlib pillow

RUN ln -sf /usr/lib/jvm/java-8-openjdk-amd64/bin/jps /usr/local/bin/jps

RUN useradd -m -s /bin/bash hadoopuser \
    && echo "hadoopuser:hadoopuser" | chpasswd \
    && usermod -aG sudo hadoopuser \
    && echo "hadoopuser ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/hadoopuser \
    && chmod 0440 /etc/sudoers.d/hadoopuser

# Install Apache Hadoop 3.3.6 from fast CDN mirror
RUN curl -fSL https://dlcdn.apache.org/hadoop/common/hadoop-3.3.6/hadoop-3.3.6.tar.gz -o /tmp/hadoop-3.3.6.tar.gz \
    && tar -xzf /tmp/hadoop-3.3.6.tar.gz -C /usr/local/ \
    && mv /usr/local/hadoop-3.3.6 /usr/local/hadoop \
    && rm -f /tmp/hadoop-3.3.6.tar.gz \
    && mkdir -p /usr/local/hadoop/data/nameNode /usr/local/hadoop/data/dataNode /usr/local/hadoop/logs

# Install Apache Pig 0.17.0
RUN curl -fSL --retry 3 https://archive.apache.org/dist/pig/pig-0.17.0/pig-0.17.0.tar.gz -o /tmp/pig-0.17.0.tar.gz \
    && tar -xzf /tmp/pig-0.17.0.tar.gz -C /home/hadoopuser/ \
    && rm -f /tmp/pig-0.17.0.tar.gz

# Copy Apache Spark 3.5.3 for BT25 (PySpark vs Pig comparison)
COPY --from=apache/spark:3.5.3 /opt/spark /home/hadoopuser/spark-3.5.3

COPY config/core-site.xml /usr/local/hadoop/etc/hadoop/core-site.xml
COPY config/hdfs-site.xml /usr/local/hadoop/etc/hadoop/hdfs-site.xml
COPY config/yarn-site.xml /usr/local/hadoop/etc/hadoop/yarn-site.xml
COPY config/mapred-site.xml /usr/local/hadoop/etc/hadoop/mapred-site.xml
COPY config/workers /usr/local/hadoop/etc/hadoop/workers

RUN echo 'export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64' >> /usr/local/hadoop/etc/hadoop/hadoop-env.sh

RUN printf 'export JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64\nexport HADOOP_HOME=/usr/local/hadoop\nexport HADOOP_COMMON_HOME=$HADOOP_HOME\nexport HADOOP_CONF_DIR=$HADOOP_HOME/etc/hadoop\nexport HADOOP_HDFS_HOME=$HADOOP_HOME\nexport HADOOP_MAPRED_HOME=$HADOOP_HOME\nexport HADOOP_YARN_HOME=$HADOOP_HOME\nexport PIG_HOME=/home/hadoopuser/pig-0.17.0\nexport PIG_CLASSPATH=$HADOOP_CONF_DIR\nexport SPARK_HOME=/home/hadoopuser/spark-3.5.3\nexport PYSPARK_PYTHON=python3\nexport PDSH_RCMD_TYPE=ssh\nexport PATH=$PATH:$JAVA_HOME/bin:$HADOOP_HOME/bin:$HADOOP_HOME/sbin:$PIG_HOME/bin:$SPARK_HOME/bin\n' > /etc/profile.d/hadoop_pig.sh \
    && cat /etc/profile.d/hadoop_pig.sh >> /home/hadoopuser/.bashrc

RUN mkdir -p /var/run/sshd /home/hadoopuser/.ssh \
    && ssh-keygen -t rsa -P "" -f /home/hadoopuser/.ssh/id_rsa \
    && cat /home/hadoopuser/.ssh/id_rsa.pub >> /home/hadoopuser/.ssh/authorized_keys \
    && printf "Host *\n  StrictHostKeyChecking no\n  UserKnownHostsFile=/dev/null\n  LogLevel ERROR\n" > /home/hadoopuser/.ssh/config \
    && chmod 700 /home/hadoopuser/.ssh \
    && chmod 600 /home/hadoopuser/.ssh/authorized_keys /home/hadoopuser/.ssh/config /home/hadoopuser/.ssh/id_rsa

RUN chown -R hadoopuser:hadoopuser /usr/local/hadoop /home/hadoopuser

COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

EXPOSE 22 9870 8088 19888 10020 9000

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
