# Build and tag the image, then run it in the background
docker build -t injest:1.0 .
#docker run -d -v ../docker_volume_data_test:/app/data  injest:1.0

