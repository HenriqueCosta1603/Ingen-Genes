# Malhas do Tripo 3D (InGen 2.0.18)

Gerado em 03/12/2026 a partir dos GLB do Tripo (HD v3.1), reduzidos para ~6.000 triângulos.

| espécie | comprimento | altura | arquivo |
|---|---|---|---|
| tyrannosaurus | 12,0 m | 6,0 m | meshes/tyrannosaurus.ingm + textures/entity/mesh/tyrannosaurus.png |
| velociraptor | 2,0 m | 1,3 m | meshes/velociraptor.ingm + textures/entity/mesh/velociraptor.png |
| deinonychus | 3,4 m | 2,2 m | meshes/deinonychus.ingm + textures/entity/mesh/deinonychus.png |

Espaço do modelo: 1 unidade = 1 bloco, Y pra cima, pés em y=0 centrados, cabeça para -Z.
Textura 1024x1024, UV com origem no topo (padrão do Minecraft).
`java/MeshModel.java` lê o formato e desenha com qualquer VertexConsumer de entidade.
